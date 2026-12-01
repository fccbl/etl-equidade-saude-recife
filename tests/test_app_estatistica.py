import math

import pandas as pd
import pytest

from src.app.estatistica import N_MINIMO, adicionar_taxa, formatar_int, formatar_pct, wilson


def test_wilson_valores_conhecidos():
    low, high = wilson(264, 10_000)         # aula 9, slide 32: IC95% = [2,34%; 2,97%]
    assert (round(100 * low, 2), round(100 * high, 2)) == (2.34, 2.97)


def test_wilson_bordas():
    assert all(math.isnan(x) for x in wilson(0, 0))
    low, high = wilson(0, 50)
    assert low == pytest.approx(0) and 0 < high < 0.1
    low, high = wilson(50, 50)
    assert high == pytest.approx(1) and 0.9 < low < 1


def test_adicionar_taxa_e_n_minimo():
    df = pd.DataFrame({"k": [5, 50, 0], "n": [10, 100, 0]})
    r = adicionar_taxa(df, "k", "n")
    assert list(r["taxa_pct"].round(1))[:2] == [50.0, 50.0] and math.isnan(r["taxa_pct"][2])
    assert list(r["taxa_ok"]) == [False, True, False]       # n=10 < N_MINIMO
    assert N_MINIMO == 30
    assert r["taxa_ic_baixo"][0] < r["taxa_ic_baixo"][1]    # menos dados, intervalo mais largo


def test_formatacao_brasileira():
    assert formatar_pct(12.34) == "12,3%" and formatar_pct(None) == "—" and formatar_pct(float("nan")) == "—"
    assert formatar_int(54257) == "54.257"


# ---------------------------------------------------------------- apoio aos graficos (Equidade e Estatistica)
def test_proporcao_por_grupo_soma_100_e_nao_muda_ao_filtrar():
    import pandas as pd
    from src.app.estatistica import proporcao_por_grupo
    df = pd.DataFrame({"g": ["a", "a", "b", "b"], "c": ["x", "y", "x", "y"], "v": [30, 70, 10, 10]})
    out = proporcao_por_grupo(df, "g", "c", "v")
    assert out.groupby("g")["pct"].sum().round(6).tolist() == [100.0, 100.0]
    assert out[(out["g"] == "a") & (out["c"] == "x")]["pct"].iloc[0] == 30.0
    assert out[out["c"] == "x"]["pct"].tolist() == [30.0, 50.0]          # filtrar a categoria depois nao vira 100%


def test_outliers_iqr_acha_so_os_pontos_fora_das_hastes():
    import pandas as pd
    from src.app.estatistica import outliers_iqr
    df = pd.DataFrame({"d": ["1"] * 9 + ["2"] * 3, "v": [50, 51, 52, 53, 54, 55, 56, 57, 5, 70, 71, 72]})
    fora = outliers_iqr(df, "d", "v")
    assert fora["v"].tolist() == [5]                                     # 5 esta muito abaixo das demais do distrito 1


def test_opcoes_sem_tira_a_variavel_do_outro_eixo():
    from src.app.estatistica import opcoes_sem
    assert opcoes_sem(["a", "b", "c"], "b") == ["a", "c"]
    assert opcoes_sem(["a", "b"], None) == ["a", "b"]


def test_comparar_profissionais_taxa_por_periodo_e_serie():
    import pandas as pd
    from src.app.estatistica import comparar_profissionais
    ev = lambda k: pd.DataFrame({"mes": ["2026-01", "2026-02", "2026-03"], "k": [k, k, k], "n": [100, 100, 100]})
    serie, resumo = comparar_profissionais({"ACS": ev(50), "Médico": ev(80)}, "k", "n", "2026-02", "2026-03")
    assert sorted(serie["profissional"].unique()) == ["ACS", "Médico"] and set(serie["mes"]) == {"2026-02", "2026-03"}
    por_prof = resumo.set_index("profissional")
    assert por_prof.loc["ACS", "taxa_pct"] == 50.0 and por_prof.loc["Médico", "n"] == 200
    assert comparar_profissionais({}, "k", "n", "2026-01", "2026-03")[0].empty
