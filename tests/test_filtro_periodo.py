"""Filtro de periodo (datas exatas): as consultas com periodo batem com as views de hoje e as telas respeitam as datas.

Leem o banco da v2 (somente SELECT), fonte mock. Sao pulados sem NEON_DATABASE_URL.
"""
import os
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.app import dados

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
PAGINAS = Path(__file__).resolve().parents[1] / "src" / "app" / "paginas"
AMPLO = ("2000-01-01", "2100-12-31")          # periodo que cobre tudo: usa a consulta com datas, nao a view


@pytest.fixture(scope="module")
def limites():
    lim = dados.intervalo_datas("mock")
    assert lim is not None, "o mock precisa estar carregado"
    return lim


def _meio(limites) -> date:
    return limites[0] + (limites[1] - limites[0]) // 2


# ---------------------------------------------------------------- consistencia dos dados
def test_equipes_no_periodo_inteiro_batem_com_a_view():
    view = dados.equipes("mock").sort_values("codigo_equipe").reset_index(drop=True)
    calc = dados.equipes("mock", *AMPLO).sort_values("codigo_equipe").reset_index(drop=True)
    assert list(view["codigo_equipe"]) == list(calc["codigo_equipe"])
    for coluna in ("total_atendimentos", "atendimentos_10_mais", "completude_raca_cor_pct", "completude_deficiencia_pct",
                   "taxa_pergunta_orientacao_10_mais_pct", "taxa_pergunta_identidade_genero_10_mais_pct"):
        pd.testing.assert_series_equal(view[coluna].astype(float), calc[coluna].astype(float), check_names=False, atol=0.001)
    assert list(view["faixa_raca_cor"]) == list(calc["faixa_raca_cor"])
    assert list(view["distrito"]) == list(calc["distrito"])


def test_equidade_distrital_no_periodo_inteiro_bate_com_a_view():
    view = dados.equidade_distrital("mock").sort_values("distrito_sanitario_codigo").reset_index(drop=True)
    calc = dados.equidade_distrital("mock", *AMPLO).sort_values("distrito_sanitario_codigo").reset_index(drop=True)
    assert list(view["distrito_sanitario_codigo"]) == list(calc["distrito_sanitario_codigo"])
    for coluna in ("total_atendimentos", "registros_com_raca_cor", "atendimentos_com_10_anos_ou_mais", "completude_raca_cor_pct",
                   "percentual_preto_ou_pardo_observado"):
        pd.testing.assert_series_equal(view[coluna].astype(float), calc[coluna].astype(float), check_names=False, atol=0.001)
    # a diferenca usa a referencia ja arredondada em 1 casa: pode variar ate ~0,1 ponto da view
    pd.testing.assert_series_equal(view["diferenca_referencia_observado_pontos_percentuais"].astype(float),
                                   calc["diferenca_referencia_observado_pontos_percentuais"].astype(float), check_names=False, atol=0.11)


def test_dois_periodos_consecutivos_somam_o_total(limites):
    meio = _meio(limites)
    total = dados.resumo("mock")["atendimentos"]
    a = dados.resumo("mock", limites[0].isoformat(), meio.isoformat())["atendimentos"]
    b = dados.resumo("mock", (meio + timedelta(days=1)).isoformat(), limites[1].isoformat())["atendimentos"]
    assert 0 < a < total and a + b == total


def test_periodo_inclui_a_data_inicial_e_a_final(limites):
    um_dia = dados.resumo("mock", limites[0].isoformat(), limites[0].isoformat())["atendimentos"]
    assert um_dia > 0                                           # a data inicial entra
    ultimo = dados.resumo("mock", limites[1].isoformat(), limites[1].isoformat())["atendimentos"]
    assert ultimo > 0                                           # a data final entra


def test_periodo_sem_atendimentos_devolve_vazio_sem_quebrar():
    vazio = ("1999-01-01", "1999-01-31")
    assert dados.resumo("mock", *vazio)["atendimentos"] == 0
    assert dados.por_distrito("mock", *vazio).empty
    assert dados.equipes("mock", *vazio).empty
    assert dados.equipe_mes("mock", *vazio).empty
    assert dados.evolucao_mensal("mock", None, *vazio).empty
    assert (dados.equidade_distrital("mock", *vazio)["total_atendimentos"] == 0).all()


def test_so_uma_das_datas_tambem_filtra(limites):
    meio = _meio(limites).isoformat()
    ate = dados.resumo("mock", None, meio)["atendimentos"]
    desde = dados.resumo("mock", meio, None)["atendimentos"]
    assert 0 < ate < dados.resumo("mock")["atendimentos"] and desde > 0


def test_evolucao_mensal_respeita_o_periodo(limites):
    meses_todos = dados.evolucao_mensal("mock")["mes"].tolist()
    ultimo_mes = meses_todos[-1]
    ini = date.fromisoformat(ultimo_mes + "-01").isoformat()
    so_ultimo = dados.evolucao_mensal("mock", None, ini, limites[1].isoformat())
    assert so_ultimo["mes"].tolist() == [ultimo_mes]


def test_equipe_mes_e_distribuicoes_respeitam_o_periodo(limites):
    meio = _meio(limites).isoformat()
    todas = dados.equipe_mes("mock")["atendimentos"].sum()
    metade = dados.equipe_mes("mock", limites[0].isoformat(), meio)["atendimentos"].sum()
    assert 0 < metade < todas
    cat_todas = dados.distribuicao_categoria("mock", "raca_cor")["registros"].sum()
    cat_metade = dados.distribuicao_categoria("mock", "raca_cor", limites[0].isoformat(), meio)["registros"].sum()
    assert 0 < cat_metade < cat_todas


# ---------------------------------------------------------------- telas
def abrir(pagina: str, periodo: tuple | None, fonte: str = "mock", **estado) -> AppTest:
    at = AppTest.from_file(str(PAGINAS / pagina), default_timeout=120)
    at.session_state["fonte"] = fonte
    if periodo is not None:                                   # o que o seletor da barra lateral deixa no estado
        lim = dados.intervalo_datas(fonte)
        at.session_state["_periodo_limites"] = lim
        at.session_state["periodo"] = periodo
    for k, v in estado.items():
        at.session_state[k] = v
    return at.run()


def _metrica(at: AppTest, rotulo: str) -> str:
    return next(m.value for m in at.metric if m.label == rotulo)


def test_visao_geral_atendimentos_mudam_com_o_periodo(limites):
    todos = abrir("visao_geral.py", None)
    metade = abrir("visao_geral.py", (limites[0], _meio(limites)))
    assert not todos.exception and not metade.exception
    n_todos = int(_metrica(todos, "Atendimentos").replace(".", ""))
    n_metade = int(_metrica(metade, "Atendimentos").replace(".", ""))
    assert 0 < n_metade < n_todos


def test_telas_avisam_quando_o_periodo_nao_tem_atendimentos(limites):
    # um periodo valido dentro dos limites, mas sem atendimentos, nao existe no mock; simulamos com limites falsos
    at = AppTest.from_file(str(PAGINAS / "equidade.py"), default_timeout=120)
    at.session_state["fonte"] = "mock"
    at.session_state["_periodo_limites"] = (date(1999, 1, 1), date(1999, 12, 31))
    at.session_state["periodo"] = (date(1999, 1, 1), date(1999, 1, 31))
    at.run()
    assert not at.exception and not at.metric
    assert "período" in at.info[0].body.lower()


@pytest.mark.parametrize("pagina", ["equidade.py", "equipes.py", "estatistica.py", "mapas.py", "visao_geral.py", "risco.py"])
def test_paginas_rodam_com_periodo_parcial(pagina, limites):
    at = abrir(pagina, (limites[0], _meio(limites)))
    assert not at.exception, [e.value for e in at.exception]


def test_equipes_do_periodo_somam_menos_que_o_total(limites):
    todas = abrir("equipes.py", None, eqp_min=1, eqp_faixas=["Baixa", "Moderada", "Alta"])
    parte = abrir("equipes.py", (limites[0], _meio(limites)), eqp_min=1, eqp_faixas=["Baixa", "Moderada", "Alta"])
    soma = lambda at: sum(int(m.value.replace(".", "")) for m in at.metric if m.label.startswith("Faixa"))
    assert 0 < soma(parte) <= soma(todas)


def test_risco_avisa_que_o_periodo_nao_se_aplica_ao_modelo(limites):
    at = abrir("risco.py", (limites[0], _meio(limites)))
    assert any("não se aplica ao modelo" in c.value for c in at.caption)


def test_equidade_comparar_profissionais_respeita_o_periodo(limites):
    at = abrir("equidade.py", (_meio(limites), limites[1]), eq_modo="Comparar profissionais")
    assert not at.exception, [e.value for e in at.exception]


# ---------------------------------------------------------------- funcoes de ui (sem banco para as escolhas)
def _periodo_com(limites, escolha):
    """Roda ui.periodo() dentro de uma execucao do Streamlit, com o estado que o seletor da barra lateral deixaria."""
    def app():
        import streamlit as st

        from src.app import ui
        st.session_state["resultado"] = ui.periodo()
    at = AppTest.from_function(app)
    at.session_state["_periodo_limites"] = limites
    at.session_state["periodo"] = escolha
    return at.run().session_state["resultado"]


def test_periodo_devolve_none_quando_vale_o_periodo_inteiro(limites):
    assert _periodo_com(limites, limites) == (None, None)


def test_periodo_devolve_as_datas_em_texto_iso(limites):
    meio = _meio(limites)
    assert _periodo_com(limites, (limites[0], meio)) == (limites[0].isoformat(), meio.isoformat())


def test_periodo_incompleto_nao_filtra(limites):
    assert _periodo_com(limites, (limites[0],)) == (None, None)          # so a data inicial escolhida (usuario ainda clicando)


# ---------------------------------------------------------------- o app inteiro (seletor da barra lateral)
RAIZ = Path(__file__).resolve().parents[1]


def _app_inteiro(monkeypatch) -> AppTest:
    monkeypatch.setenv("EQUIDADOS_MODO_DEV", "1")
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=180)
    at.session_state["fonte"] = "mock"
    return at.run()


def test_seletor_de_periodo_existe_na_barra_lateral_e_filtra_as_paginas(monkeypatch, limites):
    at = _app_inteiro(monkeypatch)
    assert not at.exception, [e.value for e in at.exception]
    seletor = next(d for d in at.sidebar.date_input if d.key == "periodo")
    assert tuple(seletor.value) == tuple(limites)                          # comeca com o periodo inteiro
    meio = _meio(limites)
    seletor.set_value((limites[0], meio)).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any(f"{limites[0]:%d/%m/%Y} a {meio:%d/%m/%Y}" in c.value for c in at.caption)       # selo mostra o periodo
    n = int(next(m.value for m in at.metric if m.label == "Atendimentos").replace(".", ""))
    assert n == dados.resumo("mock", limites[0].isoformat(), meio.isoformat())["atendimentos"]


def test_botoes_de_atalho_ajustam_as_datas(monkeypatch, limites):
    at = _app_inteiro(monkeypatch)
    next(b for b in at.sidebar.button if b.key == "periodo_30").click().run()
    seletor = next(d for d in at.sidebar.date_input if d.key == "periodo")
    assert tuple(seletor.value) == (limites[1] - timedelta(days=29), limites[1])
    next(b for b in at.sidebar.button if b.key == "periodo_tudo").click().run()
    assert tuple(next(d for d in at.sidebar.date_input if d.key == "periodo").value) == tuple(limites)


def test_trocar_para_fonte_sem_atendimentos_esconde_o_seletor(monkeypatch):
    at = _app_inteiro(monkeypatch)
    at.session_state["fonte"] = "api"
    at.run()
    assert not [d for d in at.sidebar.date_input if d.key == "periodo"]
