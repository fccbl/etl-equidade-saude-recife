"""Rastreio no MLflow: um run pai, um run filho por classificador/baseline e os dois modelos no Model Registry.
Sem banco: usa equipes ficticias e grava num SQLite temporario."""
import pandas as pd
import pytest

pytest.importorskip("mlflow")

from src.ml import rastreio  # noqa: E402
from src.ml.modelo import VERSAO_MODELO, avaliar, prever_proximo_mes  # noqa: E402
from src.ml.painel import construir_painel, de_gerador  # noqa: E402
from src.mock_service.gerador import gerar  # noqa: E402


@pytest.fixture(scope="module")
def saida():
    n = 200
    eq = pd.DataFrame({"codigo_equipe": [f"{i:010d}" for i in range(n)], "cnes_unidade": [f"{i // 3:07d}" for i in range(n)],
                       "distrito_sanitario_codigo": [f"{(i % 8) + 1:02d}" for i in range(n)]})
    painel = construir_painel(de_gerador(gerar(eq, "base", 2026).atendimentos))
    res = avaliar(painel)
    return {"fonte": "mock", "resultado": res, "previsao": prever_proximo_mes(painel, res.modelo_final, res.colunas),
            "mes_previsto": "2026-09", "controle": {"auc_media": 0.5, "prevalencia_media": 0.02}}


def test_registra_runs_metricas_e_modelos(saida, tmp_path, monkeypatch):
    import mlflow
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"sqlite:///{(tmp_path / 'm.db').as_posix()}")
    monkeypatch.chdir(tmp_path)                       # artefatos (./mlruns) ficam na pasta temporaria
    run_id = rastreio.registrar_execucao(saida, VERSAO_MODELO, {"capacidade": 0.2}, {"sintetico": True})

    cliente = mlflow.MlflowClient()
    pai = cliente.get_run(run_id)
    assert pai.data.params["mes_previsto"] == "2026-09" and pai.data.tags["fonte"] == "mock"
    assert "principal_auc" in pai.data.metrics and pai.data.metrics["controle_negativo_auc_media"] == 0.5
    filhos = mlflow.search_runs([pai.info.experiment_id], filter_string=f"tags.mlflow.parentRunId = '{run_id}'")
    assert len(filhos) == len(saida["resultado"].metricas) == 5          # 3 baselines + logistica + boosting
    registrados = {m.name for m in cliente.search_registered_models()}
    assert registrados == {rastreio.MODELO_PRINCIPAL, rastreio.MODELO_COMPARACAO}
    # o modelo registrado carrega e reproduz a previsao
    modelo = mlflow.sklearn.load_model(f"models:/{rastreio.MODELO_PRINCIPAL}/1")
    x = saida["resultado"].exemplo
    assert list(modelo.predict_proba(x)[:, 1]) == pytest.approx(list(saida["resultado"].modelo_final.predict_proba(x)[:, 1]))
