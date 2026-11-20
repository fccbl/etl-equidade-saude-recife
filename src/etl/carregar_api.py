"""Carrega os dados publicos brutos (data/bronze) no schema `api` do Neon da v2.

Le os JSON diretamente (sem MongoDB). Idempotente: apaga e recarrega as tabelas do
schema `api` numa unica transacao, entao ou tudo entra, ou nada muda.

Uso (raiz do projeto):  python -m src.etl.carregar_api
"""
import json
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import create_engine, text

from src.core.config import database_url

RAIZ = Path(__file__).resolve().parents[2]
BRONZE = RAIZ / "data" / "bronze"
TABELAS_EM_ORDEM_DE_APAGAR = ["populacao_bairro", "equipe_saude", "unidade_saude", "distrito_sanitario",
                              "censo_raca_cor", "censo_deficiencia"]


def _mais_recente(subpasta: str, prefixo: str) -> Path:
    arquivos = sorted((BRONZE / subpasta).glob(f"{prefixo}_*.json"))
    if not arquivos:
        raise FileNotFoundError(f"Sem arquivo {prefixo}_*.json em data/bronze/{subpasta}")
    return arquivos[-1]


def _ler(caminho: Path):
    return json.loads(caminho.read_text(encoding="utf-8"))


def _data_br(valor: str | None) -> date | None:
    return datetime.strptime(valor, "%d/%m/%Y").date() if valor else None


def _limpa(valor: str | None) -> str | None:
    return " ".join(valor.split()) if valor else None


def _data_do_arquivo(caminho: Path) -> date:
    return date.fromisoformat(re.search(r"\d{4}-\d{2}-\d{2}", caminho.name).group())


def _sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", str(t)) if not unicodedata.combining(c)).lower().strip()


def mapear_distrito(nome_bairro: str, mapa: dict[str, str]) -> str:
    """Bairro (nome do IBGE) -> codigo do Distrito Sanitario (mapeamento do Dados Recife). Falha em vez de adivinhar."""
    n = _sem_acento(nome_bairro)
    if n in mapa:
        return mapa[n]
    parte = _sem_acento(nome_bairro.split(" - ")[0])         # ex.: "Sitio dos Pintos - Sao Bras" no IBGE
    if parte in mapa:
        return mapa[parte]
    raise ValueError(f"Bairro sem Distrito Sanitario no Dados Recife: {nome_bairro!r}")


def montar_populacao_bairro() -> list[dict]:
    bairros = _ler(_mais_recente("ibge", "censo_bairros_recife"))["bairros"]
    mapa = {_sem_acento(r["bairro"]): f"{int(r['distrito_sanitario']):02d}"
            for r in _ler(_mais_recente("dados_recife", "distritos_bairros"))}
    linhas = []
    for b in bairros:
        linha = {"cd_bairro": b["cd_bairro"], "nome_bairro": b["nm_bairro"],
                 "distrito_sanitario_codigo": mapear_distrito(b["nm_bairro"], mapa)}
        linha.update({k: v for k, v in b.items() if k not in ("cd_bairro", "nm_bairro", "nm_subdist")})
        linhas.append(linha)
    return linhas


def montar_tabelas() -> tuple[dict[str, list[dict]], dict]:
    f_unid = _mais_recente("cnes", "estabelecimentos_detalhe_recife")
    f_eq = _mais_recente("cnes", "equipes_recife")
    f_raca = _mais_recente("ibge", "censo_raca_cor_recife")
    f_def = _mais_recente("ibge", "censo_deficiencia_tipo_recife")

    unidades_brutas = _ler(f_unid)
    distritos = {}
    unidades = []
    for u in unidades_brutas:
        cod = u.get("coDistritoSanitario")
        if cod:
            distritos[cod] = _limpa(u.get("dsDistrito"))
        unidades.append({
            "cnes": u["cnes"], "nome_fantasia": u.get("noFantasia"), "nome_empresarial": u.get("noEmpresarial"),
            "bairro": u.get("bairro"), "distrito_sanitario_codigo": cod or None,
            "endereco": u.get("noLogradouro"), "cep": u.get("cep"),
            "latitude": float(u["nuLatitude"]) if u.get("nuLatitude") else None,
            "longitude": float(u["nuLongitude"]) if u.get("nuLongitude") else None,
            "tipo_estabelecimento": u.get("dsTipoEstabelecimento"),
        })

    equipes = [{
        "codigo_equipe": e["coEquipe"], "nome_equipe": e.get("nomeEquipe"), "tipo_equipe": e.get("dsEquipe"),
        "cnes_unidade": e.get("_cnes_unidade"), "data_ativacao": _data_br(e.get("dtAtivacao")),
        "data_desativacao": _data_br(e.get("dtDesativacao")),
    } for e in _ler(f_eq)]

    raca = [{"raca_cor": r["D4N"], "populacao": int(r["V"]), "ano": int(r["D3N"])}
            for r in _ler(f_raca)[1:] if r["D4N"] != "Total"]      # [0] e o cabecalho do SIDRA

    deficiencia = [{"tipo_dificuldade": r["D4N"], "populacao": int(r["V"]), "ano": int(r["D3N"]),
                    "e_total": r["D4N"] == "Total"}
                   for r in _ler(f_def)[1:]
                   if r["D2N"] == "Pessoas de 2 anos ou mais de idade com deficiência"]

    tabelas = {
        "distrito_sanitario": [{"codigo": c, "nome": n} for c, n in sorted(distritos.items())],
        "unidade_saude": unidades, "equipe_saude": equipes,
        "censo_raca_cor": raca, "censo_deficiencia": deficiencia,
    }
    try:
        tabelas["populacao_bairro"] = montar_populacao_bairro()
    except FileNotFoundError:
        print("  (sem arquivo do Censo por bairro: rode a atualizacao para obter a populacao por distrito)")
    meta = {"extraido_em": _data_do_arquivo(f_unid),
            "referencia": f"CNES {_data_do_arquivo(f_unid)}; Censo {raca[0]['ano']} (IBGE/SIDRA)"}
    return tabelas, meta


def carregar() -> None:
    tabelas, meta = montar_tabelas()
    engine = create_engine(database_url())
    with engine.begin() as con:
        con.exec_driver_sql("SET LOCAL search_path TO api, app")
        for t in TABELAS_EM_ORDEM_DE_APAGAR:
            con.exec_driver_sql(f"DELETE FROM {t}")
        for t in ("distrito_sanitario", "unidade_saude", "equipe_saude", "censo_raca_cor", "censo_deficiencia", "populacao_bairro"):
            if t not in tabelas:
                continue
            linhas = tabelas[t]
            cols = list(linhas[0])
            con.execute(text(f"INSERT INTO {t} ({', '.join(cols)}) VALUES ({', '.join(':' + c for c in cols)})"),
                        linhas)
            print(f"  api.{t}: {len(linhas)} linhas")
        con.execute(text(
            "UPDATE app.fonte_metadados SET extraido_em = :e, referencia = :r, atualizado_em = now() "
            "WHERE fonte = 'api'"), {"e": meta["extraido_em"], "r": meta["referencia"]})
        # o schema pec usa o mesmo territorio e as mesmas referencias do Censo (nunca apaga o que ja existe)
        for t in ("distrito_sanitario", "unidade_saude", "equipe_saude", "censo_raca_cor", "censo_deficiencia", "populacao_bairro"):
            con.exec_driver_sql(f"INSERT INTO pec.{t} SELECT * FROM api.{t} ON CONFLICT DO NOTHING")
    print("schema api carregado (territorio e Censo sincronizados no pec)")


if __name__ == "__main__":
    carregar()
