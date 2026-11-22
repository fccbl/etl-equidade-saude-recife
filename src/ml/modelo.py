"""Treino e avaliacao do classificador, com baselines e avaliacao TEMPORAL.

Modelo principal (escolhido ANTES de ver o teste, para nao selecionar no conjunto de teste):
regressao logistica padronizada e interpretavel. O gradient boosting entra so como comparacao.
Baselines que o modelo precisa vencer: prevalencia, persistencia (risco = 1 - indice do ultimo mes)
e media historica.
"""
import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.ml.painel import Painel

VERSAO_MODELO = "logit-1.0"
CAPACIDADE = 0.20          # fracao das equipes que a gestao consegue apoiar por mes (parametro, nao dado)
MESES_TESTE = 2
SEMENTE = 2026


@dataclass
class Resultado:
    metricas: pd.DataFrame           # uma linha por modelo/baseline
    importancias: pd.DataFrame       # permutation importance no teste (modelo principal)
    coeficientes: pd.DataFrame       # coeficientes padronizados (modelo principal)
    meses_treino: list[str]
    meses_teste: list[str]
    prevalencia_teste: float
    modelo_final: object             # logistica reajustada com todos os meses rotulados
    colunas: list[str]
    n_treino: int = 0
    n_teste: int = 0
    modelos: dict | None = None      # modelos ajustados SO no treino, por nome ("logit", "hgb"), para o rastreio (MLflow)
    exemplo: pd.DataFrame | None = None   # algumas linhas de X, como exemplo de entrada do modelo registrado


def _modelo_logit():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000, C=1.0))


def _modelo_hgb():
    return make_pipeline(SimpleImputer(strategy="median"),
                         HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, random_state=SEMENTE))


def _topo(meta: pd.DataFrame, y: np.ndarray, score: np.ndarray, frac: float) -> tuple[float, float]:
    """Recall e precisao ao sinalizar as `frac` equipes de maior risco EM CADA MES (media dos meses)."""
    rec, prec = [], []
    for _, idx in meta.groupby("mes_alvo").indices.items():
        k = max(1, math.ceil(frac * len(idx)))
        top = idx[np.argsort(-score[idx], kind="stable")[:k]]
        pos = y[idx].sum()
        rec.append(y[top].sum() / pos if pos else np.nan)
        prec.append(y[top].sum() / k)
    return float(np.nanmean(rec)), float(np.mean(prec))


def _linha(nome: str, meta, y, score, tipo: str) -> dict:
    s = np.asarray(score, float)
    rec, prec = _topo(meta, y, s, CAPACIDADE)
    ok = len(np.unique(y)) == 2
    return {"modelo": nome, "tipo": tipo, "auc": roc_auc_score(y, s) if ok else np.nan,
            "pr_auc": average_precision_score(y, s) if ok else np.nan,
            f"recall_top{int(CAPACIDADE * 100)}": rec, f"precisao_top{int(CAPACIDADE * 100)}": prec}


def avaliar(p: Painel, meses_teste: int = MESES_TESTE) -> Resultado:
    rot = p.y.notna().to_numpy()
    X, y, meta = p.X[rot].reset_index(drop=True), p.y[rot].astype(int).to_numpy(), p.meta[rot].reset_index(drop=True)
    alvos = sorted(meta["mes_alvo"].unique())
    teste_meses, treino_meses = alvos[-meses_teste:], alvos[:-meses_teste]
    if len(treino_meses) < 1:
        raise ValueError("Meses insuficientes para separar treino e teste.")
    te = meta["mes_alvo"].isin(teste_meses).to_numpy()
    Xtr, ytr, Xte, yte, mte = X[~te], y[~te], X[te], y[te], meta[te].reset_index(drop=True)

    linhas = [_linha("Prevalência (sem informação)", mte, yte, np.full(len(yte), ytr.mean()), "baseline"),
              _linha("Persistência: risco = 1 − índice do último mês", mte, yte, 1 - Xte["comp_t"].fillna(Xte["comp_t"].median()).to_numpy(), "baseline"),
              _linha("Média histórica: risco = 1 − média até o mês", mte, yte, 1 - Xte["comp_hist"].fillna(Xte["comp_hist"].median()).to_numpy(), "baseline")]
    logit, hgb = _modelo_logit().fit(Xtr, ytr), _modelo_hgb().fit(Xtr, ytr)
    pl, ph = logit.predict_proba(Xte)[:, 1], hgb.predict_proba(Xte)[:, 1]
    linhas.append({**_linha("Regressão logística (modelo principal)", mte, yte, pl, "modelo"), "brier": brier_score_loss(yte, pl)})
    linhas.append({**_linha("Gradient boosting (comparação)", mte, yte, ph, "comparacao"), "brier": brier_score_loss(yte, ph)})

    imp = permutation_importance(logit, Xte, yte, scoring="roc_auc", n_repeats=15, random_state=SEMENTE)
    importancias = (pd.DataFrame({"variavel": X.columns, "queda_auc": imp.importances_mean, "desvio": imp.importances_std})
                    .sort_values("queda_auc", ascending=False).reset_index(drop=True))
    coef = pd.DataFrame({"variavel": X.columns, "coeficiente": logit[-1].coef_[0]}).sort_values("coeficiente", key=abs, ascending=False)

    final = _modelo_logit().fit(X, y)
    return Resultado(pd.DataFrame(linhas), importancias, coef.reset_index(drop=True), treino_meses, teste_meses,
                     float(yte.mean()), final, list(X.columns), n_treino=int(len(ytr)), n_teste=int(len(yte)),
                     modelos={"logit": logit, "hgb": hgb}, exemplo=X.head(5).copy())


def prever_proximo_mes(p: Painel, modelo, colunas: list[str]) -> pd.DataFrame:
    """Probabilidade de baixo preenchimento no mes seguinte ao ultimo observado (linhas sem alvo = ultimo mes)."""
    ultimo = p.meta["mes"].max()
    sel = (p.meta["mes"] == ultimo).to_numpy()
    prob = modelo.predict_proba(p.X[sel][colunas])[:, 1]
    out = p.meta[sel][["equipe", "mes", "distrito", "comp_t"]].reset_index(drop=True).assign(probabilidade=prob)
    out = out.sort_values("probabilidade", ascending=False).reset_index(drop=True)
    out["posicao"] = np.arange(1, len(out) + 1)
    out["risco_alto"] = out["posicao"] <= max(1, math.ceil(CAPACIDADE * len(out)))
    return out
