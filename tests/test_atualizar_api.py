"""Testes da atualizacao agendada da fonte publica. Nenhum chama a rede: o extrator e simulado."""
import json
import os
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import pytest

from src.core import frescor
from src.etl import atualizar_api as A
from src.etl.catalogo import CATALOGO, POR_NOME

HOJE = date(2026, 11, 20)
ONTEM = date(2026, 11, 19)


def estab(n, sus=True):
    return [{"id": f"id{i}", "cnes": f"{i:07d}", "noFantasia": f"U{i}", "atendeSus": "S" if sus else "N"} for i in range(n)]


def gravar(bronze, nome, dia, dados):
    ds = POR_NOME[nome]
    pasta = bronze / ds.pasta
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{ds.prefixo}_{dia:%Y-%m-%d}.json").write_text(json.dumps(dados), encoding="utf-8")


def extrator(bronze, conteudos, falhar=()):
    """Simula os scripts: escreve o arquivo de HOJE com o conteudo dado (ou falha)."""
    por_script = {d.script: d for d in CATALOGO}

    def executar(script):
        d = por_script[script]
        if d.nome in falhar:
            return False, "API fora do ar"
        if d.nome in conteudos:
            gravar(bronze, d.nome, HOJE, conteudos[d.nome])
        return True, ""
    return executar


def lista_de(bronze, nome):
    return sorted(p.name for p in (bronze / POR_NOME[nome].pasta).glob(f"{POR_NOME[nome].prefixo}_*.json"))


def test_aceita_dado_novo(tmp_path):
    gravar(tmp_path, "cnes_estabelecimentos", ONTEM, estab(100))
    r = A.processar(POR_NOME["cnes_estabelecimentos"], extrator(tmp_path, {"cnes_estabelecimentos": estab(104)}), tmp_path, HOJE)
    assert r.status == "ok" and r.registros == 104 and r.hash_conteudo
    assert len(lista_de(tmp_path, "cnes_estabelecimentos")) == 2


def test_conteudo_identico_e_sem_mudanca_e_nao_acumula_arquivo(tmp_path):
    gravar(tmp_path, "cnes_estabelecimentos", ONTEM, estab(100))
    r = A.processar(POR_NOME["cnes_estabelecimentos"], extrator(tmp_path, {"cnes_estabelecimentos": estab(100)}), tmp_path, HOJE)
    assert r.status == "sem_mudanca"
    assert lista_de(tmp_path, "cnes_estabelecimentos") == ["estabelecimentos_recife_2026-11-19.json"]     # duplicata removida


def test_hash_independe_de_quebra_de_linha_e_formatacao(tmp_path):
    dados = estab(100)
    assert A._sha(json.dumps(dados).encode()) == A._sha(json.dumps(dados, indent=2).replace("\n", "\r\n").encode())
    assert A._sha(json.dumps(dados).encode()) != A._sha(json.dumps(estab(101)).encode())
    assert A._sha(json.dumps(dados).encode()) == A._sha(json.dumps(dados[::-1]).encode())          # ordem dos registros nao conta
    alterado = [dict(d) for d in dados]
    alterado[7]["noFantasia"] = "OUTRO NOME"
    assert A._sha(json.dumps(dados).encode()) != A._sha(json.dumps(alterado).encode())            # mudanca de conteudo conta
    # arquivo anterior salvo com CRLF (Windows) e a fonte devolve o mesmo dado: continua "sem mudanca"
    pasta = tmp_path / POR_NOME["cnes_estabelecimentos"].pasta
    pasta.mkdir(parents=True)
    (pasta / "estabelecimentos_recife_2026-11-19.json").write_bytes(json.dumps(dados, indent=2).replace("\n", "\r\n").encode())
    r = A.processar(POR_NOME["cnes_estabelecimentos"], extrator(tmp_path, {"cnes_estabelecimentos": dados}), tmp_path, HOJE)
    assert r.status == "sem_mudanca"


@pytest.mark.parametrize("conteudo,trecho", [([], "vazio"), (estab(80), "queda de registros")])
def test_rejeita_vazio_e_queda_brusca_e_preserva_o_anterior(tmp_path, conteudo, trecho):
    gravar(tmp_path, "cnes_estabelecimentos", ONTEM, estab(100))
    r = A.processar(POR_NOME["cnes_estabelecimentos"], extrator(tmp_path, {"cnes_estabelecimentos": conteudo}), tmp_path, HOJE)
    assert r.status == "rejeitado" and trecho in r.mensagem
    assert lista_de(tmp_path, "cnes_estabelecimentos") == ["estabelecimentos_recife_2026-11-19.json"]     # arquivo ruim removido


def test_queda_dentro_do_limite_e_aceita(tmp_path):
    gravar(tmp_path, "cnes_estabelecimentos", ONTEM, estab(100))
    r = A.processar(POR_NOME["cnes_estabelecimentos"], extrator(tmp_path, {"cnes_estabelecimentos": estab(95)}), tmp_path, HOJE)
    assert r.status == "ok"                                                                               # 5% < 10%


def test_rejeita_json_invalido(tmp_path):
    gravar(tmp_path, "cnes_estabelecimentos", ONTEM, estab(10))
    ds = POR_NOME["cnes_estabelecimentos"]

    def corrompe(script):
        (tmp_path / ds.pasta / f"{ds.prefixo}_{HOJE:%Y-%m-%d}.json").write_text("{nao e json", encoding="utf-8")
        return True, ""
    r = A.processar(ds, corrompe, tmp_path, HOJE)
    assert r.status == "rejeitado" and "invalido" in r.mensagem
    assert len(lista_de(tmp_path, "cnes_estabelecimentos")) == 1


def test_falha_do_extrator_restaura_o_arquivo_do_mesmo_dia(tmp_path):
    gravar(tmp_path, "cnes_estabelecimentos", HOJE, estab(50))               # execucao anterior no mesmo dia
    original = (tmp_path / "cnes" / "estabelecimentos_recife_2026-11-20.json").read_bytes()
    ds = POR_NOME["cnes_estabelecimentos"]

    def quebra_no_meio(script):                                               # sobrescreve com lixo e falha
        (tmp_path / ds.pasta / f"{ds.prefixo}_{HOJE:%Y-%m-%d}.json").write_text("parcial", encoding="utf-8")
        return False, "timeout"
    r = A.processar(ds, quebra_no_meio, tmp_path, HOJE)
    assert r.status == "falhou" and "timeout" in r.mensagem
    assert (tmp_path / "cnes" / "estabelecimentos_recife_2026-11-20.json").read_bytes() == original


def test_extrator_que_nao_gera_arquivo_falha(tmp_path):
    r = A.processar(POR_NOME["cnes_estabelecimentos"], lambda s: (True, ""), tmp_path, HOJE)
    assert r.status == "falhou" and "sem gerar" in r.mensagem


def test_primeira_execucao_sem_arquivo_anterior_e_aceita(tmp_path):
    r = A.processar(POR_NOME["cnes_estabelecimentos"], extrator(tmp_path, {"cnes_estabelecimentos": estab(10)}), tmp_path, HOJE)
    assert r.status == "ok"


def test_detalhe_com_perda_silenciosa_e_rejeitado(tmp_path):
    gravar(tmp_path, "cnes_estabelecimentos", HOJE, estab(100))               # 100 atendem SUS => 100 detalhes esperados
    ds = POR_NOME["cnes_estabelecimentos_detalhe"]
    gravar(tmp_path, "cnes_estabelecimentos_detalhe", ONTEM, [{"cnes": i} for i in range(100)])
    r = A.processar(ds, extrator(tmp_path, {"cnes_estabelecimentos_detalhe": [{"cnes": i} for i in range(95)]}), tmp_path, HOJE)
    assert r.status == "rejeitado" and "perda de detalhes" in r.mensagem
    r = A.processar(ds, extrator(tmp_path, {"cnes_estabelecimentos_detalhe": [{"cnes": i} for i in range(99)]}), tmp_path, HOJE)
    assert r.status == "ok"                                                   # 99% >= 98%


def test_dependentes_sao_ignorados_se_estabelecimentos_falha(tmp_path):
    res = A.atualizar(executor=extrator(tmp_path, {}, falhar=("cnes_estabelecimentos",)), bronze=tmp_path, carregar=False, hoje=HOJE,
                      so=["cnes_estabelecimentos", "cnes_estabelecimentos_detalhe", "cnes_equipes"])
    assert {r.dataset: r.status for r in res} == {"cnes_estabelecimentos": "falhou", "cnes_estabelecimentos_detalhe": "ignorado",
                                                   "cnes_equipes": "ignorado"}


def _cenario_completo(tmp_path, novos):
    for n in ("cnes_estabelecimentos", "cnes_estabelecimentos_detalhe", "cnes_equipes"):
        gravar(tmp_path, n, ONTEM, estab(100) if n == "cnes_estabelecimentos" else [{"x": i} for i in range(100)])
    return novos


def test_carrega_so_quando_ha_dado_novo_e_cnes_consistente(tmp_path):
    chamadas = []
    mesmos = {"cnes_estabelecimentos": estab(100), "cnes_estabelecimentos_detalhe": [{"x": i} for i in range(100)],
              "cnes_equipes": [{"x": i} for i in range(100)]}
    _cenario_completo(tmp_path, mesmos)
    cnes = list(mesmos)
    A.atualizar(executor=extrator(tmp_path, mesmos), bronze=tmp_path, hoje=HOJE, so=cnes, carregador=lambda: chamadas.append("carga"))
    assert chamadas == []                                                     # tudo sem_mudanca: nao recarrega

    novos = {**mesmos, "cnes_equipes": [{"x": i} for i in range(103)]}
    A.atualizar(executor=extrator(tmp_path, novos), bronze=tmp_path, hoje=HOJE, so=cnes, carregador=lambda: chamadas.append("carga"))
    assert chamadas == ["carga"]                                              # equipes novas e conjunto consistente


def test_carga_adiada_se_cnes_inconsistente(tmp_path):
    chamadas = []
    novos = {"cnes_estabelecimentos": estab(102), "cnes_estabelecimentos_detalhe": [{"x": i} for i in range(102)],
             "cnes_equipes": []}                                              # equipes vem vazio => rejeitado
    _cenario_completo(tmp_path, novos)
    res = A.atualizar(executor=extrator(tmp_path, novos), bronze=tmp_path, hoje=HOJE,
                      so=list(novos), carregador=lambda: chamadas.append("carga"))
    assert {r.dataset: r.status for r in res}["cnes_equipes"] == "rejeitado" and chamadas == []


def test_dado_do_ibge_atualiza_mesmo_com_falha_no_cnes(tmp_path):
    chamadas = []
    sidra = [{"cabecalho": 1}] + [{"v": i} for i in range(6)]
    gravar(tmp_path, "ibge_censo_raca_cor", ONTEM, [{"cabecalho": 1}] + [{"v": i} for i in range(5)])
    res = A.atualizar(executor=extrator(tmp_path, {"ibge_censo_raca_cor": sidra}, falhar=("cnes_estabelecimentos",)), bronze=tmp_path,
                      hoje=HOJE, so=["cnes_estabelecimentos", "ibge_censo_raca_cor"], carregador=lambda: chamadas.append("carga"))
    st = {r.dataset: r.status for r in res}
    assert st == {"cnes_estabelecimentos": "falhou", "ibge_censo_raca_cor": "ok"}
    assert chamadas == ["carga"]                                              # IBGE novo; o CNES antigo segue consistente


# ---------------------------------------------------------------- frescor
def _ultimas(**idades):
    agora = datetime(2026, 11, 20, tzinfo=timezone.utc)
    linhas = [{"dataset": n, "ultima_ok": agora - timedelta(days=d), "ultimo_status": "ok", "ultima_tentativa": agora}
              for n, d in idades.items()]
    return pd.DataFrame(linhas), agora


def test_frescor_em_dia_defasado_e_sem_registro():
    todos = {d.nome: 1 for d in CATALOGO}
    ultimas, agora = _ultimas(**{**todos, "cnes_equipes": 60, "ibge_censo_raca_cor": 200})
    av = frescor.avaliar(ultimas, agora).set_index("dataset")
    assert av.loc["cnes_equipes", "situacao"] == "defasado" and av.loc["cnes_equipes", "idade_dias"] == 60    # limite 45
    assert av.loc["ibge_censo_raca_cor", "situacao"] == "ok"                                                  # limite 365
    assert av.loc["cnes_estabelecimentos", "situacao"] == "ok"
    ultimas_parcial, agora = _ultimas(cnes_equipes=1)
    av = frescor.avaliar(ultimas_parcial, agora).set_index("dataset")
    assert av.loc["cnes_estabelecimentos", "situacao"] == "sem_registro"


def test_resumo_do_alerta():
    ultimas, agora = _ultimas(**{d.nome: 1 for d in CATALOGO})
    assert frescor.resumo_alerta(frescor.avaliar(ultimas, agora)) is None
    ultimas, agora = _ultimas(**{**{d.nome: 1 for d in CATALOGO}, "cnes_equipes": 99})
    msg = frescor.resumo_alerta(frescor.avaliar(ultimas, agora))
    assert "cnes_equipes" in msg and "99 dias" in msg


def test_frescor_sem_nenhum_registro():
    vazio = pd.DataFrame(columns=["dataset", "ultima_ok", "ultimo_status", "ultima_tentativa"])
    av = frescor.avaliar(vazio, datetime(2026, 11, 20, tzinfo=timezone.utc))
    assert (av["situacao"] == "sem_registro").all() and len(av) == len(CATALOGO)


# ---------------------------------------------------------------- banco
@pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
class TestBanco:
    def test_registrar_existentes_e_idempotente_e_frescor_le_do_banco(self):
        from sqlalchemy import text
        from src.core.datasource import obter_engine
        eng = obter_engine("api")
        with eng.connect() as c:
            antes = c.execute(text("SELECT coalesce(max(id_atualizacao), 0) FROM app.fonte_atualizacao")).scalar()
        try:
            A.registrar_existentes(eng)
            segundo = A.registrar_existentes(eng)
            assert segundo == []                                              # nada novo na segunda chamada
            with eng.connect() as c:
                av = frescor.avaliar(frescor.carregar_ultimas(c))
            assert len(av) == len(CATALOGO) and (av["situacao"] != "sem_registro").all()
            assert (av["idade_dias"] >= 0).all()
        finally:
            with eng.begin() as c:                                            # nao deixa o registro de teste no banco
                c.execute(text("DELETE FROM app.fonte_atualizacao WHERE id_atualizacao > :a AND mensagem LIKE 'registro inicial%'"),
                          {"a": antes})

    def test_registrar_grava_status_e_papeis_do_app_so_leem(self):
        from sqlalchemy import text
        from sqlalchemy.exc import DBAPIError
        from src.core.datasource import obter_engine
        with obter_engine("api", "v2_leitura").connect() as c:
            assert c.execute(text("SELECT count(*) FROM app.fonte_atualizacao")).scalar() >= 0
            with pytest.raises(DBAPIError, match="permission denied"):
                c.execute(text("INSERT INTO app.fonte_atualizacao (dataset, status) VALUES ('x', 'ok')"))


def test_rejeita_detalhe_sem_unidade_que_as_equipes_citam(tmp_path):
    """Falha real de 22/11/2026: o detalhe perdeu uma unidade (0001503) e a carga quebrou na chave estrangeira equipe -> unidade."""
    detalhe = [{"cnes": f"{i:07d}", "noFantasia": f"U{i}"} for i in range(100)]
    equipes = [{"coEquipe": "E1", "_cnes_unidade": "0000005"}, {"coEquipe": "E2", "_cnes_unidade": "0000050"}]
    gravar(tmp_path, "cnes_estabelecimentos", ONTEM, estab(100))
    gravar(tmp_path, "cnes_estabelecimentos_detalhe", ONTEM, detalhe)
    gravar(tmp_path, "cnes_equipes", ONTEM, equipes)
    sem_50 = [u for u in detalhe if u["cnes"] != "0000050"]                    # 99 de 100: passa nos outros limites
    r = A.processar(POR_NOME["cnes_estabelecimentos_detalhe"],
                    extrator(tmp_path, {"cnes_estabelecimentos_detalhe": sem_50}), tmp_path, HOJE)
    assert r.status == "rejeitado" and "0000050" in r.mensagem
    assert lista_de(tmp_path, "cnes_estabelecimentos_detalhe") == ["estabelecimentos_detalhe_recife_2026-11-19.json"]   # desfeito
    completo = [dict(u, noFantasia="outro") for u in detalhe]                  # com todas as unidades, aceita
    r = A.processar(POR_NOME["cnes_estabelecimentos_detalhe"],
                    extrator(tmp_path, {"cnes_estabelecimentos_detalhe": completo}), tmp_path, HOJE)
    assert r.status == "ok"
