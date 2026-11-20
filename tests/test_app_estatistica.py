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
