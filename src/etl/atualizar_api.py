"""Atualiza a fonte publica (api): extrai, VALIDA antes de aceitar, registra e so entao carrega no banco.

Uso (raiz do projeto):
    python -m src.etl.atualizar_api                  # tudo
    python -m src.etl.atualizar_api --so cnes_equipes ibge_censo_raca_cor
    python -m src.etl.atualizar_api --sem-carga      # extrai e registra, sem carregar no Neon
    python -m src.etl.atualizar_api --registrar-existentes   # registra os arquivos que ja estao em data/bronze

Salvaguardas:
  * arquivo vazio, JSON invalido ou queda brusca de registros (> queda_max) => REJEITADO: o arquivo e removido
    e o anterior continua valendo (o carregador sempre usa o mais recente);
  * o extrator de detalhes ignora falhas individuais; aqui a perda e medida e reprovada (< 98% do esperado);
  * conteudo identico ao anterior => 'sem_mudanca' (conta como verificado, sem acumular arquivos duplicados);
  * dependentes (detalhe/equipes) so rodam se estabelecimentos foi aceito;
  * o carregamento so ocorre se houve dado novo e o conjunto CNES esta consistente.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable

from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.etl.catalogo import CATALOGO, POR_NOME, Dataset
from src.extract.lgpd import tem_dado_pessoal

RAIZ = Path(__file__).resolve().parents[2]
BRONZE = RAIZ / "data" / "bronze"
TIMEOUT_S = 40 * 60
MINIMO_DETALHE = 0.98
FALHAS = {"falhou", "rejeitado", "ignorado"}
GRUPO_CNES = ("cnes_estabelecimentos", "cnes_estabelecimentos_detalhe", "cnes_equipes")

Executor = Callable[[str], tuple[bool, str]]


@dataclass
class Resultado:
    dataset: str
    status: str
    arquivo: str | None = None
    registros: int | None = None
    hash_conteudo: str | None = None
    mensagem: str = ""
    duracao_s: float = 0.0


def executar_subprocesso(script: str) -> tuple[bool, str]:
    try:
        r = subprocess.run([sys.executable, str(RAIZ / "src" / "extract" / script)], cwd=RAIZ, capture_output=True, text=True,
                           timeout=TIMEOUT_S, env={**os.environ, "PYTHONUTF8": "1"}, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return False, f"tempo limite de {TIMEOUT_S // 60} min excedido"
    if r.returncode != 0:
        saida = (r.stderr or r.stdout or "").strip().splitlines()
        return False, saida[-1][:300] if saida else f"codigo de saida {r.returncode}"
    return True, ""


def arquivos(bronze: Path, d: Dataset) -> list[Path]:
    return sorted((bronze / d.pasta).glob(f"{d.prefixo}_????-??-??.json"))


def _sha(b: bytes) -> str:
    """Hash do conteudo (JSON canonico), nao dos bytes: quebra de linha, espacos e ordem das chaves nao mudam o resultado.

    Assim o mesmo dado gera o mesmo hash no Windows e no runner Linux do GitHub. A ordem dos registros da lista tambem
    nao conta: o CNES devolve as equipes em ordem diferente a cada consulta (verificado em duas execucoes seguidas)."""
    def canon(x):
        return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    try:
        dados = json.loads(b.decode("utf-8"))
        canonico = (("[" + ",".join(sorted(canon(i) for i in dados)) + "]") if isinstance(dados, list) else canon(dados)).encode("utf-8")
    except (ValueError, UnicodeDecodeError):
        canonico = b
    return hashlib.sha256(canonico).hexdigest()


def _esperado_detalhe(bronze: Path) -> int | None:
    """Quantos detalhes deveriam existir: estabelecimentos que atendem SUS no arquivo de estabelecimentos mais recente."""
    fs = arquivos(bronze, POR_NOME["cnes_estabelecimentos"])
    if not fs:
        return None
    return sum(1 for e in json.loads(fs[-1].read_text(encoding="utf-8")) if e.get("atendeSus") == "S")


def _unidades_ausentes(d: Dataset, dados: list, bronze: Path) -> list[str]:
    """Unidades que as equipes citam e que o detalhe nao tem (a carga viola a chave estrangeira equipe -> unidade).
    Compara o arquivo novo com o mais recente do outro lado do par; sem o outro arquivo, nao ha o que conferir."""
    def mais_recente(nome):
        fs = arquivos(bronze, POR_NOME[nome])
        return json.loads(fs[-1].read_text(encoding="utf-8")) if fs else None
    if d.nome == "cnes_equipes":
        equipes, detalhe = dados, mais_recente("cnes_estabelecimentos_detalhe")
    elif d.nome == "cnes_estabelecimentos_detalhe":
        equipes, detalhe = mais_recente("cnes_equipes"), dados
    else:
        return []
    if equipes is None or detalhe is None:
        return []
    return sorted({e.get("_cnes_unidade") for e in equipes} - {u.get("cnes") for u in detalhe} - {None})


def processar(d: Dataset, executor: Executor, bronze: Path, hoje: date) -> Resultado:
    inicio = time.time()
    alvo = bronze / d.pasta / f"{d.prefixo}_{hoje:%Y-%m-%d}.json"
    backup = alvo.read_bytes() if alvo.exists() else None                     # execucao anterior no mesmo dia
    anteriores = [f for f in arquivos(bronze, d) if f != alvo]
    referencia = backup if backup is not None else (anteriores[-1].read_bytes() if anteriores else None)
    esperado = _esperado_detalhe(bronze) if d.nome == "cnes_estabelecimentos_detalhe" else None

    def desfazer():
        if backup is not None:
            alvo.write_bytes(backup)
        elif alvo.exists():
            alvo.unlink()

    def fim(status: str, msg: str = "", **kw) -> Resultado:
        return Resultado(d.nome, status, mensagem=msg, duracao_s=round(time.time() - inicio, 1), **kw)

    ok, msg = executor(d.script)
    if not ok:
        desfazer()
        return fim("falhou", msg)
    if not alvo.exists():
        return fim("falhou", "o extrator terminou sem gerar o arquivo esperado")
    conteudo = alvo.read_bytes()
    try:
        dados = json.loads(conteudo.decode("utf-8"))
        n = d.contar(dados)
    except Exception as ex:                                                    # JSON invalido, formato inesperado
        desfazer()
        return fim("rejeitado", f"conteudo invalido: {type(ex).__name__}")
    if isinstance(dados, list) and (pessoais := tem_dado_pessoal(dados)):      # LGPD: nada de CPF, e-mail ou telefone no bronze
        desfazer()
        return fim("rejeitado", f"o arquivo traz dados pessoais ({', '.join(sorted(pessoais))}); o extrator deve removê-los (src/extract/lgpd.py)")
    if n == 0:
        desfazer()
        return fim("rejeitado", "o arquivo veio vazio")
    n_ref = d.contar(json.loads(referencia.decode("utf-8"))) if referencia else None
    if n_ref and n < (1 - d.queda_max) * n_ref:
        desfazer()
        return fim("rejeitado", f"queda de registros: {n} contra {n_ref} no arquivo anterior (limite de {int(d.queda_max * 100)}%)", registros=n)
    if esperado and n < MINIMO_DETALHE * esperado:
        desfazer()
        return fim("rejeitado", f"perda de detalhes: {n} de {esperado} esperados (minimo {int(MINIMO_DETALHE * 100)}%)", registros=n)
    if isinstance(dados, list) and (ausentes := _unidades_ausentes(d, dados, bronze)):
        desfazer()
        return fim("rejeitado", f"equipes citam {len(ausentes)} unidade(s) ausente(s) do detalhe do CNES ({', '.join(ausentes[:5])}); "
                                "a carga violaria a chave estrangeira", registros=n)
    h = _sha(conteudo)
    if referencia is not None and _sha(referencia) == h:
        if backup is None:
            alvo.unlink()                                                       # duplicata: nao acumula arquivo igual
        return fim("sem_mudanca", "conteudo identico ao anterior", registros=n, hash_conteudo=h)
    return fim("ok", "dado novo aceito", arquivo=alvo.name, registros=n, hash_conteudo=h)


# ---------------------------------------------------------------------------
# Registro no banco
# ---------------------------------------------------------------------------
def registrar(engine: Engine, r: Resultado) -> None:
    with engine.begin() as con:
        con.execute(text("INSERT INTO app.fonte_atualizacao (dataset, status, arquivo, registros, hash_conteudo, mensagem, duracao_s) "
                         "VALUES (:d, :s, :a, :n, :h, :m, :t)"),
                    {"d": r.dataset, "s": r.status, "a": r.arquivo, "n": r.registros, "h": r.hash_conteudo,
                     "m": r.mensagem, "t": r.duracao_s})


def registrar_existentes(engine: Engine, bronze: Path = BRONZE) -> list[str]:
    """Registra como 'ok' (na data do arquivo) os conjuntos que ja tem arquivo em bronze e nenhum registro no banco."""
    feitos = []
    with engine.begin() as con:
        com_registro = {r[0] for r in con.execute(text("SELECT DISTINCT dataset FROM app.fonte_atualizacao"))}
        for d in CATALOGO:
            fs = arquivos(bronze, d)
            if d.nome in com_registro or not fs:
                continue
            f = fs[-1]
            dia = date.fromisoformat(f.stem.rsplit("_", 1)[1])
            conteudo = f.read_bytes()
            con.execute(text("INSERT INTO app.fonte_atualizacao (dataset, executado_em, status, arquivo, registros, hash_conteudo, mensagem) "
                             "VALUES (:d, :t, 'ok', :a, :n, :h, 'registro inicial do arquivo ja existente em data/bronze')"),
                        {"d": d.nome, "t": datetime(dia.year, dia.month, dia.day, tzinfo=timezone.utc), "a": f.name,
                         "n": d.contar(json.loads(conteudo.decode("utf-8"))), "h": _sha(conteudo)})
            feitos.append(d.nome)
    return feitos


# ---------------------------------------------------------------------------
# Orquestracao
# ---------------------------------------------------------------------------
def atualizar(executor: Executor = executar_subprocesso, bronze: Path = BRONZE, engine: Engine | None = None,
              carregar: bool = True, so: list[str] | None = None, hoje: date | None = None,
              carregador: Callable[[], None] | None = None) -> list[Resultado]:
    hoje = hoje or datetime.now(timezone.utc).date()
    if engine is not None:
        registrar_existentes(engine, bronze)
    resultados: dict[str, Resultado] = {}
    for d in CATALOGO:
        if so and d.nome not in so:
            continue
        dep = resultados.get(d.depende_de) if d.depende_de else None
        if dep is not None and dep.status in FALHAS:
            r = Resultado(d.nome, "ignorado", mensagem=f"dependencia {d.depende_de} nao foi atualizada ({dep.status})")
        else:
            print(f"-> {d.nome} ...", flush=True)
            r = processar(d, executor, bronze, hoje)
        resultados[d.nome] = r
        print(f"   {r.status}: {r.mensagem} ({r.registros if r.registros is not None else '-'} registros)", flush=True)
        if engine is not None:
            registrar(engine, r)

    houve_novo = any(r.status == "ok" for r in resultados.values())
    # CNES e um conjunto de tres arquivos que precisam casar entre si (equipes -> unidades). Se nada do CNES e novo, os arquivos
    # antigos continuam consistentes (mesmo que uma tentativa tenha falhado). Se ALGO e novo, todos precisam ter sido aceitos.
    cnes_tocado = [resultados[n] for n in GRUPO_CNES if n in resultados]
    cnes_consistente = not any(r.status == "ok" for r in cnes_tocado) or all(r.status in ("ok", "sem_mudanca") for r in cnes_tocado)
    if carregar and houve_novo and cnes_consistente:
        print("-> carregando no banco (schemas api e pec) ...", flush=True)
        if carregador is None:
            from src.etl.carregar_api import carregar as carregador
        carregador()
    elif carregar and houve_novo:
        print("-> carga adiada: o conjunto CNES ficou inconsistente (algum arquivo falhou ou foi rejeitado).", flush=True)
    return list(resultados.values())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sem-carga", action="store_true")
    ap.add_argument("--so", nargs="+", choices=list(POR_NOME))
    ap.add_argument("--registrar-existentes", action="store_true")
    a = ap.parse_args()
    from src.core.datasource import obter_engine
    eng = obter_engine("api")
    if a.registrar_existentes:
        print("registrados:", registrar_existentes(eng) or "nada novo")
        sys.exit(0)
    res = atualizar(engine=eng, carregar=not a.sem_carga, so=a.so)
    print("\nResumo:", {r.dataset: r.status for r in res})
    sys.exit(1 if any(r.status in ("falhou", "rejeitado") for r in res) else 0)
