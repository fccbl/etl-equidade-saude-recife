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


# ---------------------------------------------------------------- telas (cada tela tem o seu filtro)
def abrir(pagina: str, periodo: tuple | None, fonte: str = "mock", **estado) -> AppTest:
    at = AppTest.from_file(str(PAGINAS / pagina), default_timeout=120)
    at.session_state["fonte"] = fonte
    if periodo is not None:                                   # o que o filtro da propria pagina deixa no estado
        at.session_state[f"per_{pagina.removesuffix('.py')}"] = periodo
    for k, v in estado.items():
        at.session_state[k] = v
    return at.run()


def _metrica(at: AppTest, rotulo: str) -> str:
    return next(m.value for m in at.metric if m.label == rotulo)


PAGINAS_COM_FILTRO = ["visao_geral.py", "equidade.py", "equipes.py", "estatistica.py", "mapas.py"]


@pytest.mark.parametrize("pagina", PAGINAS_COM_FILTRO)
def test_cada_pagina_de_atendimentos_tem_o_seu_filtro_de_periodo(pagina, limites):
    at = abrir(pagina, None)
    assert not at.exception, [e.value for e in at.exception]
    filtro = [d for d in at.date_input if d.key == f"per_{pagina.removesuffix('.py')}"]
    assert len(filtro) == 1 and tuple(filtro[0].value) == tuple(limites)         # comeca com o periodo inteiro
    assert {b.label for b in at.button if b.key.startswith("per_")} >= {"Tudo", "Últimos 90 dias", "Últimos 30 dias"}


def test_risco_nao_tem_filtro_de_periodo():
    at = abrir("risco.py", None)
    assert not at.exception and not [d for d in at.date_input if d.key.startswith("per_")]


def test_a_barra_lateral_nao_tem_filtro_de_periodo(monkeypatch):
    monkeypatch.setenv("EQUIDADOS_MODO_DEV", "1")
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py"), default_timeout=180)
    at.session_state["fonte"] = "mock"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.sidebar.date_input


def test_visao_geral_atendimentos_mudam_com_o_periodo(limites):
    todos = abrir("visao_geral.py", None)
    metade = abrir("visao_geral.py", (limites[0], _meio(limites)))
    assert not todos.exception and not metade.exception
    n_todos = int(_metrica(todos, "Atendimentos").replace(".", ""))
    n_metade = int(_metrica(metade, "Atendimentos").replace(".", ""))
    assert 0 < n_metade < n_todos
    assert n_metade == dados.resumo("mock", limites[0].isoformat(), _meio(limites).isoformat())["atendimentos"]


def test_mudar_as_datas_no_widget_filtra_a_pagina(limites):
    at = abrir("equipes.py", None, eqp_min=1)
    campo = next(d for d in at.date_input if d.key == "per_equipes")
    campo.set_value((limites[0], _meio(limites))).run()
    assert not at.exception, [e.value for e in at.exception]
    soma = sum(int(m.value.replace(".", "")) for m in at.metric if m.label.startswith("Faixa"))
    todas = abrir("equipes.py", None, eqp_min=1)
    soma_todas = sum(int(m.value.replace(".", "")) for m in todas.metric if m.label.startswith("Faixa"))
    assert 0 < soma <= soma_todas


def test_botoes_de_atalho_ajustam_as_datas(limites):
    at = abrir("equidade.py", None)
    next(b for b in at.button if b.key == "per_equidade_30").click().run()
    assert tuple(next(d for d in at.date_input if d.key == "per_equidade").value) == (limites[1] - timedelta(days=29), limites[1])
    next(b for b in at.button if b.key == "per_equidade_tudo").click().run()
    assert tuple(next(d for d in at.date_input if d.key == "per_equidade").value) == tuple(limites)


def test_telas_avisam_quando_o_periodo_nao_tem_atendimentos(limites):
    # o mock nao tem um periodo valido sem atendimentos; usamos a funcao de consulta para provar o vazio e a tela com o aviso
    assert dados.resumo("mock", "1999-01-01", "1999-01-31")["atendimentos"] == 0
    at = AppTest.from_function(_pagina_com_periodo_vazio, default_timeout=120)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert "período" in at.info[0].body.lower()


def _pagina_com_periodo_vazio():
    from src.app import ui
    ui.exigir_periodo("mock", "1999-01-01", "1999-01-31")


@pytest.mark.parametrize("pagina", PAGINAS_COM_FILTRO + ["risco.py"])
def test_paginas_rodam_com_periodo_parcial(pagina, limites):
    at = abrir(pagina, (limites[0], _meio(limites)))
    assert not at.exception, [e.value for e in at.exception]


def test_equipes_com_periodo_curto_explica_quando_ninguem_atinge_o_minimo(limites):
    ultimos = (limites[1] - timedelta(days=29), limites[1])
    at = abrir("equipes.py", ultimos)                           # minimo padrao de 30 atendimentos por equipe
    assert not at.exception and any("Nenhuma equipe tem" in i.body for i in at.info)


def test_equidade_comparar_profissionais_respeita_o_periodo(limites):
    at = abrir("equidade.py", (_meio(limites), limites[1]), eq_modo="Comparar profissionais")
    assert not at.exception, [e.value for e in at.exception]


def test_filtro_na_fonte_sem_atendimentos_nao_aparece():
    for pagina in ("visao_geral.py", "mapas.py"):
        at = abrir(pagina, None, fonte="api")
        assert not at.exception and not [d for d in at.date_input if d.key.startswith("per_")]


# ---------------------------------------------------------------- o que o filtro devolve para as consultas
def _filtro_com(limites, escolha):
    """Roda ui.filtro_periodo dentro de uma execucao do Streamlit, com o estado que o widget deixaria."""
    def app():
        import streamlit as st

        from src.app import ui
        st.session_state["resultado"] = ui.filtro_periodo("mock", "teste")
    at = AppTest.from_function(app, default_timeout=120)
    at.session_state["per_teste"] = escolha
    return at.run().session_state["resultado"]


def test_filtro_devolve_none_quando_vale_o_periodo_inteiro(limites):
    assert _filtro_com(limites, limites) == (None, None)


def test_filtro_devolve_as_datas_em_texto_iso(limites):
    meio = _meio(limites)
    assert _filtro_com(limites, (limites[0], meio)) == (limites[0].isoformat(), meio.isoformat())


def test_filtro_incompleto_nao_filtra(limites):
    assert _filtro_com(limites, (limites[0],)) == (None, None)           # so a data inicial escolhida (usuario ainda clicando)


def test_escolha_fora_dos_limites_volta_para_o_periodo_inteiro(limites):
    assert _filtro_com(limites, (date(1990, 1, 1), date(1990, 2, 1))) == (None, None)       # ex.: sobrou de outra fonte
