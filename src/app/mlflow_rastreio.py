"""Liga a pagina Risco ao MLflow: busca, no servidor MLflow, o run da execucao exibida e compara com o que a tela mostra.

So le (API REST publica do servidor, sem dependencia do pacote mlflow no app). Se o servidor nao responder (o plano gratuito do Render
dorme), a pagina continua funcionando e mostra apenas os links. O endereco vem de MLFLOW_PUBLIC_URL (vazio = desliga a consulta).
"""
import json
import os
import urllib.request
from dataclasses import dataclass

import streamlit as st

URL_PADRAO = "https://equidados-mlflow.onrender.com"
EXPERIMENTO = "equidados-risco-baixo-preenchimento"
# O plano gratuito do Render leva ~60 s para acordar; com 8 s a primeira visita sempre falhava.
TIMEOUT = 75


def url_base() -> str:
    return os.getenv("MLFLOW_PUBLIC_URL", URL_PADRAO).strip().rstrip("/")


@dataclass
class RunMLflow:
    run_id: str
    experimento_id: str
    nome: str
    metricas: dict[str, float]
    parametros: dict[str, str]


def _post(base: str, caminho: str, corpo: dict) -> dict:
    req = urllib.request.Request(f"{base}/api/2.0/mlflow/{caminho}", json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:          # noqa: S310  (URL fixa de configuracao, so leitura)
        return json.load(r)


@st.cache_data(ttl=600, show_spinner=False)
def _buscar(base: str, fonte: str, mes_previsto: str) -> RunMLflow | None:
    """Resposta DEFINITIVA do servidor (run ou None = nao tem). Erro de rede levanta excecao, e o cache nao guarda excecao:
    assim uma falha por servidor dormindo nao fica grudada por 10 minutos."""
    exps = _post(base, "experiments/search", {"max_results": 50}).get("experiments", [])
    exp = next((e for e in exps if e["name"] == EXPERIMENTO), None)
    if exp is None:
        return None
    runs = _post(base, "runs/search", {"experiment_ids": [exp["experiment_id"]], "max_results": 50}).get("runs", [])
    alvo = f"{fonte} · prevê {mes_previsto}"
    run = next((r for r in runs if r["info"].get("run_name") == alvo), None)
    if run is None:
        return None
    return RunMLflow(run["info"]["run_id"], exp["experiment_id"], alvo, {m["key"]: float(m["value"]) for m in run["data"].get("metrics", [])},
                     {p["key"]: p["value"] for p in run["data"].get("params", [])})


def buscar_run(base: str, fonte: str, mes_previsto: str) -> RunMLflow | None:
    """O run `<fonte> · prevê <mes>` do experimento da pagina Risco, ou None se o servidor nao respondeu ou nao tem o run."""
    try:
        return _buscar(base, fonte, mes_previsto)
    except Exception:                                                # servidor dormindo, sem rede, resposta inesperada
        return None


buscar_run.clear = _buscar.clear                                     # type: ignore[attr-defined]


def links(base: str, run: RunMLflow | None) -> dict[str, str]:
    exp = run.experimento_id if run else "1"
    out = {"Experimentos": f"{base}/#/experiments/{exp}", "Modelos registrados": f"{base}/#/models"}
    if run:
        out = {"Run desta execução": f"{base}/#/experiments/{run.experimento_id}/runs/{run.run_id}", **out}
    return out


def comparar(tela: dict[str, float | None], run: RunMLflow) -> list[dict]:
    """Linhas (metrica, valor na tela, valor no MLflow, confere?). Confere = iguais ate a 3a casa (a tela arredonda)."""
    chaves = {"AUC": "principal_auc", "AUC precisão-revocação": "principal_pr_auc", "Revocação (top da capacidade)": "principal_recall_top20",
              "Precisão (top da capacidade)": "principal_precisao_top20", "Brier": "principal_brier", "Prevalência no teste": "prevalencia_teste",
              "AUC no controle negativo": "controle_negativo_auc_media"}
    linhas = []
    for rotulo, chave in chaves.items():
        a, b = tela.get(rotulo), run.metricas.get(chave)
        if a is None or b is None:
            continue
        linhas.append({"Métrica": rotulo, "Nesta tela": float(a), "No MLflow": float(b), "Confere": abs(float(a) - float(b)) <= 0.0015})
    return linhas
