"""Pre-calcula os resultados de ML que o dashboard offline (app_ml/) mostra, e grava em data/ml/resultados/.

O dashboard nao treina nada ao abrir: le estes CSVs (comparacao de modelos, KPI justo e previsao do proximo mes). Assim abre em
segundos, com qualquer maquina, sem banco e sem MLflow. Para refazer depois de mudar dados ou parametros:

    python -m src.ml.exportar_dataset        (se o gerador mudou)
    python -m src.ml.exportar_resultados     (~1,5 min)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.ml import comparar_modelos as CM
from src.ml import kpi_justo as K
from src.ml.modelo import CAPACIDADE

PASTA = Path(__file__).resolve().parents[2] / "data" / "ml" / "resultados"
MESES_TESTE_KPI = ["2026-07", "2026-08"]


def _json_params(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["params"] = df["params"].map(lambda d: json.dumps({k: (None if v is None else (v.item() if hasattr(v, "item") else v)) for k, v in d.items()},
                                                          ensure_ascii=False))
    return df


def previsao_proximo_mes(r: CM.Resultado) -> pd.DataFrame:
    """Modelo escolhido (melhores hiperparametros), reajustado com TODOS os meses rotulados, aplicado ao ultimo mes observado."""
    p = pd.read_csv(CM.PAINEL_CSV, dtype={"equipe": str, "distrito": str})
    rotulado = p[CM.ALVO].notna()
    modelo = r.estimadores[r.escolhido]
    from sklearn.base import clone
    final = clone(modelo).fit(p.loc[rotulado].drop(columns=CM.NAO_FEATURES), p.loc[rotulado, CM.ALVO].astype(int))
    ultimo = p[p["mes"] == p["mes"].max()].reset_index(drop=True)
    prob = final.predict_proba(ultimo.drop(columns=CM.NAO_FEATURES))[:, 1]
    out = ultimo[["equipe", "distrito", "mes", "comp_t"]].assign(probabilidade=prob)
    out["mes_previsto"] = (pd.Period(out["mes"].iloc[0], freq="M") + 1).strftime("%Y-%m")
    return out.sort_values("probabilidade", ascending=False).reset_index(drop=True)


def calibracao(r: CM.Resultado, faixas: int = 5) -> pd.DataFrame:
    """Probabilidade prevista x fracao observada no holdout, em faixas de igual tamanho (modelo escolhido)."""
    d = r.dados
    p = r.estimadores[r.escolhido].predict_proba(d.X.iloc[d.teste])[:, 1]
    df = pd.DataFrame({"previsto": p, "observado": d.y[d.teste]})
    df["faixa"] = pd.qcut(df["previsto"], faixas, labels=range(1, faixas + 1), duplicates="drop")
    return df.groupby("faixa", observed=True).agg(previsto=("previsto", "mean"), observado=("observado", "mean"), n=("observado", "size")).reset_index()


def exportar() -> dict:
    PASTA.mkdir(parents=True, exist_ok=True)
    r = CM.comparar(n_boot=300)
    r.cv_padrao.to_csv(PASTA / "cv_padrao.csv", index=False)
    _json_params(r.busca).to_csv(PASTA / "busca.csv", index=False)
    _json_params(r.melhores).to_csv(PASTA / "melhores.csv", index=False)
    r.holdout.to_csv(PASTA / "holdout.csv", index=False)
    calibracao(r).to_csv(PASTA / "calibracao.csv", index=False)
    previsao_proximo_mes(r).to_csv(PASTA / "previsao_proximo_mes.csv", index=False)

    ctx = K.contexto_mensal()
    kpi = K.calcular(ctx)
    kpi.equipes.to_csv(PASTA / "kpi_equipes.csv", index=False)
    validade = K.validade_preditiva(ctx, MESES_TESTE_KPI)
    validade.to_csv(PASTA / "kpi_validade.csv", index=False)
    meta = {"escolhido": r.escolhido, "meses_treino": r.dados.meses_treino, "meses_teste": r.dados.meses_teste,
            "n_treino": int(len(r.dados.treino)), "n_teste": int(len(r.dados.teste)), "n_folds": len(r.dados.folds),
            "prevalencia_treino": float(r.dados.y[r.dados.treino].mean()), "prevalencia_teste": float(r.dados.y[r.dados.teste].mean()),
            "capacidade": CAPACIDADE, "coeficientes_contexto": {k: float(v) for k, v in kpi.coeficientes.items()},
            "comparacao_rankings": K.comparar_rankings(kpi), "segundos": round(r.segundos, 1)}
    (PASTA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


if __name__ == "__main__":
    m = exportar()
    print(f"Resultados em {PASTA}: escolhido = {m['escolhido']}")
