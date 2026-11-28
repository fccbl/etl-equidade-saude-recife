"""Estatistica descritiva da pagina Estatistica: valores conferidos a mao (sem banco)."""
import math

import pandas as pd
import pytest

from src.app import descritiva as d


def _mes(equipe, distrito, mes, atend, raca, defi=None, a10=None, ori=None, gen=None, acs=0, idosos=0):
    a10 = atend if a10 is None else a10
    return {"codigo_equipe": equipe, "nome_equipe": f"Equipe {equipe}", "distrito": distrito, "mes": mes,
            "atendimentos": atend, "atendimentos_10_mais": a10, "perguntou_raca": raca,
            "perguntou_deficiencia": raca if defi is None else defi, "perguntou_orientacao": a10 if ori is None else ori,
            "perguntou_genero": a10 if gen is None else gen, "atend_acs": acs, "atend_idosos": idosos}


@pytest.fixture
def base():
    return pd.DataFrame([
        _mes("A", "1", "2026-01", 50, 25, acs=10), _mes("A", "1", "2026-02", 50, 35, acs=10),   # A: 60/100 = 60%
        _mes("B", "1", "2026-01", 100, 80, acs=50),                                              # B: 80%
        _mes("C", "2", "2026-02", 40, 36, acs=30),                                               # C: 90%
        _mes("D", "2", "2026-02", 0, 0, a10=0),                                                  # D: sem atendimento
    ])


def test_por_equipe_soma_os_meses_e_respeita_o_periodo(base):
    eq = d.por_equipe(base).set_index("codigo_equipe")
    assert eq.loc["A", "atendimentos"] == 100 and eq.loc["A", "raca_pct"] == pytest.approx(60)
    assert eq.loc["B", "acs_pct"] == pytest.approx(50)
    assert math.isnan(eq.loc["D", "raca_pct"])                       # n = 0 nao vira 0%
    so_jan = d.por_equipe(base, "2026-01", "2026-01").set_index("codigo_equipe")
    assert set(so_jan.index) == {"A", "B"} and so_jan.loc["A", "raca_pct"] == pytest.approx(50)
    assert d.por_equipe(base, "2027-01").empty


def test_medidas_conferidas_a_mao():
    m = d.medidas(pd.Series([60.0, 80.0, 90.0, None]))
    assert m["n"] == 3
    assert m["media"] == pytest.approx(230 / 3)
    assert m["mediana"] == pytest.approx(80)
    # variancia amostral: soma dos desvios ao quadrado / (n - 1)
    media = 230 / 3
    var = sum((x - media) ** 2 for x in (60, 80, 90)) / 2
    assert m["variancia"] == pytest.approx(var)
    assert m["desvio_padrao"] == pytest.approx(math.sqrt(var))
    assert m["cv_pct"] == pytest.approx(100 * math.sqrt(var) / media)
    assert (m["minimo"], m["maximo"]) == (60, 90)


def test_medidas_de_serie_vazia_e_de_um_valor():
    assert d.medidas(pd.Series([], dtype=float)) == {"n": 0}
    um = d.medidas(pd.Series([42.0]))
    assert um["media"] == 42 and math.isnan(um["variancia"])


def test_classe_modal_e_moda_discreta():
    assert d.classe_modal(pd.Series([61, 62, 64, 71, 99])) == (60, 65)
    assert d.classe_modal(pd.Series([12, 17]), largura=5) == (10, 15)             # empate: a menor classe
    assert d.classe_modal(pd.Series([], dtype=float)) is None
    assert d.moda_discreta(pd.Series([3, 5, 5, 3, 1])) == [3, 5]                  # bimodal


def test_correlacao_perfeita_e_reta():
    eq = pd.DataFrame({"x": [1, 2, 3, 4, 5], "y": [3, 5, 7, 9, 11]})
    r = d.correlacao(eq, "x", "y")
    assert r["pearson"] == pytest.approx(1) and r["spearman"] == pytest.approx(1)
    assert (r["inclinacao"], r["intercepto"]) == (pytest.approx(2), pytest.approx(1))
    assert d.correlacao(eq.head(2), "x", "y") == {"n": 2}                         # poucos pontos: nao calcula
    assert d.forca(-0.75) == "muito forte" and d.forca(0.05) == "desprezível"


def test_matriz_de_correlacao_tem_diagonal_1(base):
    mc = d.matriz_correlacao(d.por_equipe(base).dropna(subset=["raca_pct"]))
    diag = mc[mc["var_x"] == mc["var_y"]]
    assert not diag.empty and (diag["r"].round(9) == 1).all()


def test_serie_mensal_e_tendencia(base):
    s = d.serie_mensal(base, "raca", n_minimo=1).set_index("mes")
    assert s.loc["2026-01", "equipes"] == 2 and s.loc["2026-01", "media"] == pytest.approx(65)   # (50% + 80%) / 2
    assert s.loc["2026-02", "mediana"] == pytest.approx(80)                                       # 70% e 90%
    assert (s["inferior"] >= 0).all() and (s["superior"] <= 100).all()
    assert d.tendencia(s.reset_index()) is None                                                   # 2 meses: sem reta
    crescente = pd.DataFrame({"mes": ["a", "b", "c", "d"], "media": [10.0, 20.0, 30.0, 40.0]})
    assert d.tendencia(crescente)["inclinacao"] == pytest.approx(10)


def test_tabela_de_medidas_tem_os_quatro_indicadores(base):
    t = d.tabela_medidas(d.por_equipe(base))
    assert list(t["Indicador"]) == [v[0] for v in d.INDICADORES.values()]
    assert {"Média", "Mediana", "Classe modal", "Variância", "Desvio padrão"} <= set(t.columns)
