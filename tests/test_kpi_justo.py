"""KPI justo: o ajuste de contexto tira o efeito do mix de profissionais, o encolhimento respeita o volume e a faixa respeita o IC.
Sem banco: usa data/ml/atendimentos_mock.csv.gz e um contexto sintetico construido de proposito."""
import numpy as np
import pandas as pd
import pytest

from src.ml import kpi_justo as K


@pytest.fixture(scope="module")
def ctx():
    return K.contexto_mensal()


def test_contexto_mensal_tem_uma_linha_por_equipe_e_mes(ctx):
    assert ctx.groupby(["equipe", "mes"]).size().max() == 1 and ctx["equipe"].nunique() == 415
    assert set(K.CONTEXTO) <= set(ctx.columns) and ctx["comp"].between(0, 1).all() and ctx["acs"].between(0, 1).all()


def test_ajuste_remove_o_efeito_do_mix_de_acs():
    s = K.simular_contexto_variado()
    k = K.calcular(s).equipes
    acs_medio = s.groupby("equipe")["acs"].mean().reindex(k["equipe"]).to_numpy()
    r_bruto = np.corrcoef(k["observado"], acs_medio)[0, 1]
    r_ajust = np.corrcoef(k["kpi_ajustado"], acs_medio)[0, 1]
    assert r_bruto < -0.7                      # o indice bruto castiga quem tem mais ACS
    assert abs(r_ajust) < 0.25                 # o KPI ajustado nao castiga


def test_encolhimento_segue_o_volume_e_nunca_aumenta_o_efeito():
    s = K.simular_contexto_variado()
    eq = K.calcular(s).equipes
    assert eq["fator_confianca"].between(0, 1).all()
    assert (eq["kpi_ajustado"].abs() <= eq["residuo_bruto"].abs() + 1e-12).all()
    assert np.corrcoef(eq["atendimentos"], eq["fator_confianca"])[0, 1] > 0.9      # mais atendimentos, mais confianca no dado da equipe


def test_faixa_respeita_o_intervalo_de_confianca():
    eq = K.calcular(K.simular_contexto_variado()).equipes
    assert (eq.loc[eq["situacao"] == "abaixo do esperado", "ic_alto"] < 0).all()
    assert (eq.loc[eq["situacao"] == "acima do esperado", "ic_baixo"] > 0).all()
    dentro = eq[eq["situacao"] == "dentro do esperado"]
    assert ((dentro["ic_baixo"] <= 0) & (dentro["ic_alto"] >= 0)).all()
    assert (eq["posicao_ajustada"].sort_values().to_numpy() == np.arange(1, len(eq) + 1)).all()


def test_calcular_ate_um_mes_nao_usa_o_futuro(ctx):
    antes = K.calcular(ctx, ate_mes="2026-05").equipes.set_index("equipe")
    futuro = ctx.copy()
    futuro.loc[futuro["mes"] > "2026-05", "comp"] = 0.0         # destruir o futuro nao pode mudar nada
    depois = K.calcular(futuro, ate_mes="2026-05").equipes.set_index("equipe")
    pd.testing.assert_series_equal(antes["kpi_ajustado"], depois["kpi_ajustado"].reindex(antes.index))
    assert antes["meses"].max() == 5


def test_validade_preditiva_e_comparacao_de_rankings(ctx):
    v = K.validade_preditiva(ctx, ["2026-07", "2026-08"])
    assert len(v) == 3 and v["auc"].between(0.5, 1).all()
    c = K.comparar_rankings(K.calcular(ctx))
    assert -1 <= c["spearman_postos"] <= 1 and c["equipes_que_saem_do_top"] == c["equipes_que_entram_no_top"]


def test_registra_experimento_do_kpi_no_mlflow(ctx, tmp_path, monkeypatch):
    mlflow = pytest.importorskip("mlflow")
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"sqlite:///{(tmp_path / 'm.db').as_posix()}")
    monkeypatch.chdir(tmp_path)
    run_id = K.registrar_mlflow(ctx, ["2026-07", "2026-08"])
    run = mlflow.MlflowClient().get_run(run_id)
    assert "coef_acs" in run.data.metrics and run.data.metrics["coef_acs"] < 0 and "auc_kpi_ajustado" in run.data.metrics
