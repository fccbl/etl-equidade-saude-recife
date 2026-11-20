"""Cenario base_territorial: so a raca/cor muda em relacao ao base, e passa a seguir o Censo por distrito."""
import os

import numpy as np
import pandas as pd
import pytest

from src.mock_service.gerador import gerar
from src.mock_service.territorial import negra_por_distrito
from src.mock_service.validacao import validar, validar_negra_por_distrito

# duas referencias deliberadamente muito diferentes, para o teste nao passar por acaso
REFS = {"01": {"Branca": .20, "Preta": .30, "Amarela": .005, "Parda": .49, "Indígena": .005},
        "02": {"Branca": .70, "Preta": .05, "Amarela": .005, "Parda": .24, "Indígena": .005}}


@pytest.fixture(scope="module")
def equipes():
    n = 120
    return pd.DataFrame({"codigo_equipe": [f"{i:010d}" for i in range(n)], "cnes_unidade": [f"{i // 3:07d}" for i in range(n)],
                         "distrito_sanitario_codigo": [f"{(i % 2) + 1:02d}" for i in range(n)]})


@pytest.fixture(scope="module")
def pares(equipes):
    base = gerar(equipes, "base", 2026).atendimentos
    terr = gerar(equipes, "base_territorial", 2026, racas_por_distrito=REFS).atendimentos
    return base, terr


def test_exige_a_referencia_territorial(equipes):
    with pytest.raises(ValueError, match="racas_por_distrito"):
        gerar(equipes, "base_territorial", 2026)


def test_so_a_raca_cor_difere_do_base(pares):
    base, terr = pares
    pd.testing.assert_frame_equal(base.drop(columns=["raca_cor"]), terr.drop(columns=["raca_cor"]))     # todo o resto identico
    assert base["raca_cor"].notna().equals(terr["raca_cor"].notna())                                     # quem foi perguntado e o mesmo
    assert not base["raca_cor"].equals(terr["raca_cor"])


def test_cada_distrito_segue_a_sua_proporcao(pares):
    _, terr = pares
    esperado = negra_por_distrito(REFS)
    contagens = []
    for d, g in terr.groupby("distrito_sanitario_codigo"):
        r = g["raca_cor"].dropna()
        contagens.append({"distrito": d, "k": int(r.isin(["Preta", "Parda"]).sum()), "n": len(r)})
    res = validar_negra_por_distrito(pd.DataFrame(contagens), esperado, confianca=0.99)
    assert res["dentro_tolerancia"].all(), res[["categoria", "referencia", "estimativa", "dif_pp"]]
    assert res.loc[0, "estimativa"] < 0.55 < res.loc[1, "estimativa"] + 0.0 or abs(res.loc[0, "estimativa"] - res.loc[1, "estimativa"]) > 0.3


def test_o_base_nao_segue_o_distrito_e_a_validacao_distrital_detecta(pares):
    """O cenario base usa a proporcao do Recife em todo distrito: contra uma referencia distrital muito diferente, REPROVA."""
    base, _ = pares
    contagens = [{"distrito": d, "k": int(g["raca_cor"].dropna().isin(["Preta", "Parda"]).sum()), "n": g["raca_cor"].notna().sum()}
                 for d, g in base.groupby("distrito_sanitario_codigo")]
    res = validar_negra_por_distrito(pd.DataFrame(contagens), negra_por_distrito(REFS), confianca=0.99)
    assert not res["dentro_tolerancia"].all()


def test_validacao_municipal_de_raca_nao_se_aplica_ao_territorial(pares):
    _, terr = pares
    testes, _ = validar(terr, confianca=0.99)
    raca = testes[testes["variavel"] == "Raça/cor"]
    assert (~raca["dentro_tolerancia"]).any()            # por isso a pagina troca o teste municipal pelo distrital neste cenario


@pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
def test_com_a_referencia_real_do_censo_por_bairro():
    from sqlalchemy import text
    from src.core.datasource import obter_engine
    from src.mock_service.territorial import racas_por_distrito
    with obter_engine("api", "v2_leitura").connect() as con:
        racas = racas_por_distrito(con)
        equipes = pd.read_sql(text("SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM v_equipes WHERE tipo_equipe LIKE 'ESF%' "
                                   "AND data_desativacao IS NULL AND distrito_sanitario_codigo IS NOT NULL"), con)
    assert set(racas) == {f"{i:02d}" for i in range(1, 9)} and all(abs(sum(p.values()) - 1) < 1e-9 for p in racas.values())
    a = gerar(equipes, "base_territorial", 2026, racas_por_distrito=racas).atendimentos
    contagens = [{"distrito": d, "k": int(g["raca_cor"].dropna().isin(["Preta", "Parda"]).sum()), "n": int(g["raca_cor"].notna().sum())}
                 for d, g in a.groupby("distrito_sanitario_codigo")]
    res = validar_negra_por_distrito(pd.DataFrame(contagens), negra_por_distrito(racas), confianca=0.99)
    assert len(res) == 8 and res["dentro_tolerancia"].all(), res[["categoria", "referencia", "estimativa", "dif_pp"]]
    assert res["estimativa"].max() - res["estimativa"].min() > 0.25          # a variacao territorial real aparece nos dados
