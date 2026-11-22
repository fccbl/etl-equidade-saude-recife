"""Testes do pipeline de ML. Os de painel/modelo nao precisam de banco (equipes ficticias)."""
import os

import numpy as np
import pandas as pd
import pytest

from src.ml.modelo import avaliar, prever_proximo_mes
from src.ml.painel import HISTORICO_MINIMO, LIMIAR_BAIXA, construir_painel, de_gerador
from src.mock_service.gerador import gerar


@pytest.fixture(scope="module")
def equipes():
    n = 300
    return pd.DataFrame({"codigo_equipe": [f"{i:010d}" for i in range(n)], "cnes_unidade": [f"{i // 3:07d}" for i in range(n)],
                         "distrito_sanitario_codigo": [f"{(i % 8) + 1:02d}" for i in range(n)]})


@pytest.fixture(scope="module")
def base(equipes):
    return de_gerador(gerar(equipes, "base", 2026).atendimentos)


@pytest.fixture(scope="module")
def painel(base):
    return construir_painel(base)


def test_painel_estrutura(painel, base):
    assert len(painel.X) == len(painel.y) == len(painel.meta)
    assert (painel.meta["historico"] >= HISTORICO_MINIMO).all()
    ultimo = painel.meta["mes"].max()
    assert painel.y[painel.meta["mes"] == ultimo].isna().all()          # ultimo mes: sem alvo (e o que se preve)
    assert painel.y[painel.meta["mes"] != ultimo].notna().all()
    assert {"comp_t", "comp_hist", "acs_hist"} <= set(painel.X.columns) and any(c.startswith("dist_") for c in painel.X.columns)


def test_alvo_e_o_indice_do_mes_seguinte(painel, base):
    """y(t) = [indice composto de t+1 < limiar], recalculado a mao para uma equipe."""
    from src.ml.painel import agregar_mensal
    m = agregar_mensal(base)
    eq = painel.meta["equipe"].iloc[0]
    linhas = painel.meta[painel.meta["equipe"] == eq]
    for i, r in linhas.iterrows():
        if pd.isna(painel.y[i]):
            continue
        assert painel.y[i] == float(m.loc[(eq, r["mes_alvo"]), "comp"] < LIMIAR_BAIXA)


def test_sem_vazamento_do_futuro(base):
    """Trocar os dados DEPOIS do mes t nao pode alterar as features da linha do mes t."""
    p1 = construir_painel(base)
    corte = sorted(base["mes"].unique())[-3]              # t = antepenultimo mes
    alterada = base.copy()
    futuro = alterada["mes"] > corte
    alterada.loc[futuro, ["raca", "defi", "ori", "gen"]] = 0           # destroi o preenchimento futuro
    p2 = construir_painel(alterada)
    for p in (p1, p2):
        p.X.index = pd.MultiIndex.from_frame(p.meta[["equipe", "mes"]])
    a = p1.X[p1.meta.set_index(["equipe", "mes"]).index.get_level_values("mes") <= corte]
    b = p2.X.loc[a.index]
    pd.testing.assert_frame_equal(a, b)                    # features ate t identicas
    ys = p1.y.to_numpy()[(p1.meta["mes"] == corte).to_numpy()], p2.y.to_numpy()[(p2.meta["mes"] == corte).to_numpy()]
    assert not np.array_equal(ys[0], ys[1])               # ja o ALVO (t+1) muda: prova que o teste detectaria vazamento


def test_modelo_supera_a_prevalencia_e_prediz_o_proximo_mes(painel):
    r = avaliar(painel)
    m = r.metricas.set_index("modelo")
    principal = m.loc["Regressão logística (modelo principal)"]
    assert principal["auc"] > 0.9 and principal["auc"] > m.loc["Prevalência (sem informação)", "auc"] + 0.3
    assert r.meses_treino and r.meses_teste and not set(r.meses_treino) & set(r.meses_teste)
    assert max(r.meses_treino) < min(r.meses_teste)         # avaliacao temporal: teste sempre depois do treino
    prev = prever_proximo_mes(painel, r.modelo_final, r.colunas)
    assert len(prev) == painel.meta["equipe"].nunique() and prev["probabilidade"].between(0, 1).all()
    assert prev["risco_alto"].sum() == int(np.ceil(0.2 * len(prev))) and prev["posicao"].is_monotonic_increasing
    assert prev["probabilidade"].is_monotonic_decreasing


def test_reprodutivel(painel):
    a, b = avaliar(painel).metricas, avaliar(painel).metricas
    pd.testing.assert_frame_equal(a, b)


def test_controle_negativo_nao_acerta(equipes):
    """Sem desigualdade persistente entre equipes, o classificador nao pode prever bem. Se previsse, haveria vazamento."""
    aucs = []
    for seed in (2026, 7, 99):
        r = avaliar(construir_painel(de_gerador(gerar(equipes, "sem_efeito_equipe", seed).atendimentos)))
        aucs.append(float(r.metricas.loc[r.metricas["tipo"] == "modelo", "auc"].iloc[0]))
    assert 0.35 < np.mean(aucs) < 0.65, aucs


@pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
def test_executar_grava_e_le_resultados():
    from sqlalchemy import text
    from src.core.datasource import obter_engine
    from src.ml.executar import executar
    s = executar("mock", persistir=True, com_controle=False, com_mlflow=False)
    try:
        with obter_engine("mock", "v2_leitura").connect() as c:
            ex = c.execute(text("SELECT sintetico, mes_previsto, prevalencia_teste, metricas -> 'modelos' -> 3 ->> 'modelo' AS m "
                                "FROM app.ml_execucao WHERE id_execucao = :i"), {"i": s["id_execucao"]}).one()
            assert ex.sintetico is True and ex.m.startswith("Regress")
            n = c.execute(text("SELECT count(*), count(*) FILTER (WHERE risco_alto) FROM app.ml_predicao_equipe WHERE id_execucao = :i"),
                          {"i": s["id_execucao"]}).one()
            equipes = c.execute(text("SELECT count(DISTINCT codigo_equipe) FROM v_atendimentos")).scalar()
            assert n[0] == equipes and n[1] == int(np.ceil(0.2 * equipes))
    finally:
        with obter_engine("mock").begin() as c:       # nao deixa execucoes de teste no banco
            c.execute(text("DELETE FROM app.ml_execucao WHERE id_execucao = :i"), {"i": s["id_execucao"]})
