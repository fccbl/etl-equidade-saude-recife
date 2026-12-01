"""Rastreio dos experimentos de ML no MLflow (parametros, metricas, artefatos, modelos e Model Registry).

Um *run* pai por execucao do pipeline e um *run* filho por classificador/baseline avaliado. O modelo principal
(regressao logistica, reajustada com todos os meses) e o gradient boosting de comparacao vao para o Model Registry.

Onde fica: por padrao em ./mlflow (SQLite + artefatos), fora do git. Para outro destino, defina MLFLOW_TRACKING_URI.
Ver os experimentos:  mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db

O import do mlflow e preguicoso: o app Streamlit nao depende dele (so o job de ML, ver ml/requirements-ml.txt).
"""
import os
import tempfile
from pathlib import Path

import pandas as pd

EXPERIMENTO = "equidados-risco-baixo-preenchimento"
MODELO_PRINCIPAL = "equidados-risco-logit"          # nome no Model Registry
MODELO_COMPARACAO = "equidados-risco-hgb"
PASTA = Path("mlflow")
# O MLflow 3 serializa o sklearn com skops e recusa tipos fora da lista segura. Estes dois sao do proprio numpy/sklearn
# (o dtype dos arrays e a arvore do gradient boosting); nada vindo de arquivo externo entra nesta lista.
TIPOS_CONFIAVEIS = ["numpy.dtype", "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"]


def configurar(experimento: str = EXPERIMENTO):
    """Aponta o MLflow para o destino local (ou MLFLOW_TRACKING_URI), ativa o experimento e devolve o modulo mlflow."""
    import mlflow
    uri, artefatos = os.environ.get("MLFLOW_TRACKING_URI"), None
    if not uri:                                      # padrao: SQLite e artefatos juntos, em ./mlflow
        PASTA.mkdir(exist_ok=True)
        uri, artefatos = f"sqlite:///{(PASTA / 'mlflow.db').as_posix()}", (PASTA / "artefatos").resolve().as_uri()
    mlflow.set_tracking_uri(uri)
    if mlflow.get_experiment_by_name(experimento) is None:
        mlflow.create_experiment(experimento, artifact_location=artefatos)
    mlflow.set_experiment(experimento)
    return mlflow


def _numeros(linha: pd.Series) -> dict:
    return {k: float(v) for k, v in linha.items() if isinstance(v, (int, float)) and pd.notna(v)}


def registrar_execucao(saida: dict, versao_modelo: str, parametros: dict, tags: dict) -> str:
    """Grava a execucao no MLflow e devolve o run_id do run pai."""
    import mlflow.sklearn
    from mlflow.models import infer_signature
    mlflow = configurar()
    res, previsao, controle = saida["resultado"], saida["previsao"], saida["controle"]
    por_nome = {"Regressão logística (modelo principal)": ("logit", MODELO_PRINCIPAL, res.modelo_final),
                "Gradient boosting (comparação)": ("hgb", MODELO_COMPARACAO, res.modelos["hgb"])}

    with mlflow.start_run(run_name=f"{saida['fonte']} · prevê {saida['mes_previsto']}") as pai:
        mlflow.set_tags({"fonte": saida["fonte"], "versao_modelo": versao_modelo, **{k: str(v) for k, v in tags.items()}})
        mlflow.log_params({**{k: str(v) for k, v in parametros.items()},
                           "meses_treino": ",".join(res.meses_treino), "meses_teste": ",".join(res.meses_teste),
                           "mes_previsto": saida["mes_previsto"], "n_treino": res.n_treino, "n_teste": res.n_teste})
        principal = res.metricas[res.metricas["tipo"] == "modelo"].iloc[0]
        mlflow.log_metrics({f"principal_{k}": v for k, v in _numeros(principal).items()})
        mlflow.log_metric("prevalencia_teste", res.prevalencia_teste)
        if controle:
            mlflow.log_metric("controle_negativo_auc_media", controle["auc_media"])
            mlflow.log_metric("controle_negativo_prevalencia_media", controle["prevalencia_media"])

        with tempfile.TemporaryDirectory() as d:
            for nome, df in {"metricas": res.metricas, "importancias_permutacao": res.importancias,
                             "coeficientes": res.coeficientes, "previsao_proximo_mes": previsao}.items():
                caminho = Path(d) / f"{nome}.csv"
                df.to_csv(caminho, index=False)
                mlflow.log_artifact(str(caminho), "tabelas")

        proba_exemplo = res.modelo_final.predict_proba(res.exemplo)[:, 1]
        assinatura = infer_signature(res.exemplo, proba_exemplo)
        for _, linha in res.metricas.iterrows():                      # um run filho por classificador/baseline
            with mlflow.start_run(run_name=linha["modelo"], nested=True):
                mlflow.set_tag("tipo", linha["tipo"])
                mlflow.log_metrics(_numeros(linha))
                if linha["modelo"] in por_nome:
                    _, registro, modelo = por_nome[linha["modelo"]]
                    mlflow.sklearn.log_model(modelo, name="modelo", signature=assinatura, input_example=res.exemplo,
                                             registered_model_name=registro, skops_trusted_types=TIPOS_CONFIAVEIS)
        return pai.info.run_id
