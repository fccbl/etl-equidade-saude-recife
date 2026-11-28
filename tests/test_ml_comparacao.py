"""Comparacao de modelos: validacao temporal sem vazamento, busca, escolha antes do holdout e rastreio em varios experimentos do MLflow.
Sem banco: usa data/ml/painel_equipe_mes.csv e um SQLite temporario."""
import numpy as np
import pytest

from src.ml import comparar_modelos as CM


@pytest.fixture(scope="module")
def dados():
    return CM.carregar()


@pytest.fixture(scope="module")
def resultado(dados):
    return CM.comparar(dados, rapido=True, n_boot=30)


def test_folds_temporais_nunca_validam_no_passado_do_treino(dados):
    assert len(dados.folds) == len(dados.meses_treino) - 1 >= 2
    for ate, val in dados.folds:
        assert dados.meta["mes_alvo"].iloc[ate].max() < dados.meta["mes_alvo"].iloc[val].min()      # treina antes, valida depois
        assert set(ate) <= set(dados.treino) and set(val) <= set(dados.treino)                     # o holdout nunca entra na CV


def test_holdout_vem_depois_do_treino_e_nao_ha_alvo_nas_features(dados):
    assert max(dados.meses_treino) < min(dados.meses_teste)
    assert not set(dados.treino) & set(dados.teste)
    assert not set(CM.NAO_FEATURES) & set(dados.X.columns)
    assert dados.meta["mes_alvo"].iloc[dados.teste].min() > dados.meta["mes_alvo"].iloc[dados.treino].max()


def test_compara_os_modelos_da_lista_do_enunciado_mais_extras(resultado):
    nomes = set(resultado.melhores["modelo"])
    assert {"KNN", "Árvore de Decisão", "Random Forest", "AdaBoost"} <= nomes
    assert set(resultado.melhores.loc[resultado.melhores["familia"] == "extra", "modelo"]) == {"Regressão logística", "Gradient boosting"}
    assert set(resultado.melhores["busca"]) == {"grid", "random"}
    assert (resultado.busca.groupby("modelo").size() >= 2).all()                                  # mais de uma combinacao por modelo


def test_modelo_escolhido_e_o_de_maior_auc_na_validacao_cruzada(resultado):
    melhor_cv = resultado.melhores.sort_values("auc_cv", ascending=False).iloc[0]["modelo"]
    assert resultado.escolhido == melhor_cv
    assert resultado.holdout.loc[resultado.holdout["tipo"] == "escolhido", "modelo"].tolist() == [melhor_cv]


def test_holdout_traz_baselines_ic_valido_e_modelos_acima_do_acaso(resultado):
    h = resultado.holdout.set_index("modelo")
    assert {"Prevalência (sem informação)", "Persistência: risco = 1 − índice do último mês",
            "Média histórica: risco = 1 − média até o mês"} <= set(h.index)
    assert (h["auc_ic_baixo"] <= h["auc"] + 1e-9).all() and (h["auc"] <= h["auc_ic_alto"] + 1e-9).all()
    assert h.loc["Prevalência (sem informação)", "auc"] == pytest.approx(0.5)
    assert (h.loc[resultado.melhores["modelo"], "auc"] > 0.9).all()


def test_auc_com_ic_bootstrap_por_equipe():
    y = np.array([0, 1, 0, 1, 0, 1, 0, 1])
    auc, lo, hi = CM.auc_com_ic(y, y.astype(float), np.array(list("aabbccdd")), n_boot=50)
    assert auc == lo == hi == 1.0


def test_registra_tres_experimentos_e_so_o_melhor_vai_ao_registry(resultado, tmp_path, monkeypatch):
    mlflow = pytest.importorskip("mlflow")
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"sqlite:///{(tmp_path / 'm.db').as_posix()}")
    monkeypatch.chdir(tmp_path)
    CM.registrar_mlflow(resultado)
    cliente = mlflow.MlflowClient()
    for nome in (CM.EXP_CV, CM.EXP_BUSCA, CM.EXP_HOLDOUT):
        assert cliente.get_experiment_by_name(nome) is not None
    runs_cv = mlflow.search_runs(experiment_names=[CM.EXP_CV])
    assert len(runs_cv) == len(resultado.cv_padrao) == 6 and "metrics.auc_medio" in runs_cv
    runs_busca = mlflow.search_runs(experiment_names=[CM.EXP_BUSCA])
    assert len(runs_busca) == len(resultado.busca) + resultado.busca["modelo"].nunique()      # um pai por modelo e um filho por combinacao
    runs_h = mlflow.search_runs(experiment_names=[CM.EXP_HOLDOUT])
    assert len(runs_h) == len(resultado.holdout) and "metrics.auc_ic_baixo" in runs_h
    assert {m.name for m in cliente.search_registered_models()} == {CM.MODELO_MELHOR}
    modelo = mlflow.sklearn.load_model(f"models:/{CM.MODELO_MELHOR}/1")
    x = resultado.dados.X.iloc[resultado.dados.teste].head(5)
    esperado = resultado.estimadores[resultado.escolhido].predict_proba(x)[:, 1]
    assert list(modelo.predict_proba(x)[:, 1]) == pytest.approx(list(esperado))
