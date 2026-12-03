"""Treina, avalia e grava o classificador de equipes com risco de baixo preenchimento.

Uso (raiz do projeto):  python -m ml.executar --fonte mock

Em fonte SINTETICA isto demonstra a tecnica e o pipeline; nao e achado sobre o Recife.
Junto do modelo roda um CONTROLE NEGATIVO: o mesmo pipeline num cenario sem desigualdade persistente entre
equipes. Se o modelo "acertasse" la, o pipeline estaria vazando informacao.
"""
import argparse
import json
import math

import numpy as np
import pandas as pd
from sqlalchemy import text

from params import modelo_aula09 as P
from src.core.config import FONTES
from src.core.datasource import metadados, obter_engine
from ml import kpi_justo as K
from ml.modelo import CAPACIDADE, SEMENTE, VERSAO_MODELO, avaliar, prever_proximo_mes
from ml.painel import construir_painel, de_gerador, de_view
from src.mock_service.gerador import gerar

SEMENTES_CONTROLE = (2026, 7, 99)


def _limpo(v):
    """NaN/inf -> None e numpy -> python, para o jsonb."""
    if isinstance(v, (np.floating, float)):
        return None if (math.isnan(v) or math.isinf(v)) else float(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    return v


def _registros(df: pd.DataFrame) -> list[dict]:
    return [{k: _limpo(v) for k, v in r.items()} for r in df.to_dict(orient="records")]


def carregar_atendimentos(fonte: str) -> pd.DataFrame:
    with obter_engine(fonte, "v2_leitura").connect() as con:
        v = pd.read_sql(text("SELECT codigo_equipe, distrito_sanitario_codigo, data_atendimento, profissional_tipo, idade, "
                             "raca_cor, deficiencia_tipo, deseja_informar_orientacao_sexual, deseja_informar_identidade_genero "
                             "FROM v_atendimentos WHERE distrito_sanitario_codigo IS NOT NULL"), con)
    if v.empty:
        raise RuntimeError(f"A fonte {fonte!r} nao tem atendimentos.")
    return de_view(v)


def _equipes_para_controle() -> pd.DataFrame:
    with obter_engine("api", "v2_leitura").connect() as con:
        return pd.read_sql(text("SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM v_equipes "
                                "WHERE tipo_equipe LIKE 'ESF%' AND data_desativacao IS NULL AND distrito_sanitario_codigo IS NOT NULL"), con)


def controle_negativo(equipes: pd.DataFrame | None = None) -> dict:
    equipes = _equipes_para_controle() if equipes is None else equipes
    aucs, prevs = [], []
    for s in SEMENTES_CONTROLE:
        r = avaliar(construir_painel(de_gerador(gerar(equipes, "sem_efeito_equipe", s).atendimentos)))
        aucs.append(float(r.metricas.loc[r.metricas["tipo"] == "modelo", "auc"].iloc[0]))
        prevs.append(r.prevalencia_teste)
    return {"cenario": "sem_efeito_equipe", "sementes": list(SEMENTES_CONTROLE), "auc_por_semente": aucs,
            "auc_media": float(np.mean(aucs)), "prevalencia_media": float(np.mean(prevs))}


def _kpi_justo(atend: pd.DataFrame, meses: list[str]) -> dict:
    """KPI justo por equipe + resumo (coeficientes, comparacao de rankings, validade preditiva nos dois ultimos meses)."""
    ctx = K.contexto_de_atendimentos(atend)
    k = K.calcular(ctx)
    alvos = meses[-2:] if len(meses) >= 3 else []
    validade = K.validade_preditiva(ctx, alvos) if alvos else pd.DataFrame(columns=["medida", "auc"])
    return {"equipes": k.equipes,
            "resumo": {"coeficientes_contexto": {c: float(v) for c, v in k.coeficientes.items()},
                       "comparacao_rankings": {a: _limpo(b) for a, b in K.comparar_rankings(k).items()},
                       "validade_preditiva": _registros(validade), "meses_alvo_validade": alvos}}


def executar(fonte: str, persistir: bool = True, com_controle: bool = True, com_mlflow: bool = True) -> dict:
    if fonte not in FONTES:
        raise ValueError(fonte)
    atend = carregar_atendimentos(fonte)
    painel = construir_painel(atend)
    res = avaliar(painel)
    previsao = prever_proximo_mes(painel, res.modelo_final, res.colunas)
    meses = sorted(painel.meta["mes"].unique())
    mes_previsto = (pd.Period(meses[-1], freq="M") + 1).strftime("%Y-%m")        # mes seguinte ao ultimo observado
    meta = metadados(fonte)
    controle = controle_negativo() if com_controle else None
    kpi = _kpi_justo(atend, meses)
    saida = {"fonte": fonte, "resultado": res, "previsao": previsao, "mes_previsto": mes_previsto, "controle": controle, "kpi": kpi}
    if not persistir:
        return saida

    parametros = {"capacidade": CAPACIDADE, "semente": SEMENTE, "versao_parametros": P.VERSAO_PARAMETROS,
                  "alvo": "indice composto do mes seguinte < 0,50"}
    run_mlflow = None
    if com_mlflow:                                   # rastreio dos experimentos e dos modelos (Model Registry)
        from ml import rastreio
        run_mlflow = rastreio.registrar_execucao(saida, VERSAO_MODELO, parametros,
                                                 {"sintetico": bool(meta["sintetico"]), "referencia": meta.get("referencia") or ""})
    metricas = {"modelos": _registros(res.metricas), "controle_negativo": controle,
                "n_treino": res.n_treino, "n_teste": res.n_teste, "capacidade": CAPACIDADE, "kpi": kpi["resumo"]}
    ref = f"cenario {meta['cenario']}, semente {meta['semente']}" if meta.get("cenario") else (meta.get("referencia") or "")
    with obter_engine(fonte).begin() as con:
        id_exec = con.execute(text(
            "INSERT INTO app.ml_execucao (fonte, versao_modelo, sintetico, referencia, meses_treino, meses_teste, mes_previsto, "
            "prevalencia_teste, metricas, importancias, parametros) VALUES (:f, :v, :s, :r, :mt, :ms, :mp, :p, "
            "CAST(:m AS jsonb), CAST(:i AS jsonb), CAST(:pa AS jsonb)) RETURNING id_execucao"),
            {"f": fonte, "v": VERSAO_MODELO, "s": bool(meta["sintetico"]), "r": ref, "mt": res.meses_treino, "ms": res.meses_teste,
             "mp": str(mes_previsto), "p": res.prevalencia_teste, "m": json.dumps(metricas),
             "i": json.dumps({"permutacao": _registros(res.importancias), "coeficientes": _registros(res.coeficientes)}),
             "pa": json.dumps({**parametros, "mlflow_run_id": run_mlflow})}).scalar()
        con.execute(text("INSERT INTO app.ml_predicao_equipe (id_execucao, codigo_equipe, probabilidade, posicao, risco_alto, comp_ultimo) "
                         "VALUES (:i, :e, :p, :pos, :r, :c)"),
                    [{"i": id_exec, "e": r.equipe, "p": float(r.probabilidade), "pos": int(r.posicao), "r": bool(r.risco_alto),
                      "c": _limpo(r.comp_t)} for r in previsao.itertuples()])
        con.execute(text("INSERT INTO app.ml_kpi_equipe (id_execucao, codigo_equipe, atendimentos, meses, observado, esperado, kpi_ajustado, "
                         "erro_padrao, ic_baixo, ic_alto, situacao, posicao_bruta, posicao_ajustada) VALUES (:i, :e, :a, :m, :o, :x, :k, :s, "
                         ":lo, :hi, :si, :pb, :pa)"),
                    [{"i": id_exec, "e": r.equipe, "a": int(r.atendimentos), "m": int(r.meses), "o": float(r.observado), "x": float(r.esperado),
                      "k": float(r.kpi_ajustado), "s": float(r.erro_padrao), "lo": float(r.ic_baixo), "hi": float(r.ic_alto),
                      "si": r.situacao, "pb": int(r.posicao_bruta), "pa": int(r.posicao_ajustada)} for r in kpi["equipes"].itertuples()])
    saida["id_execucao"], saida["mlflow_run_id"] = int(id_exec), run_mlflow
    return saida


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fonte", default="mock", choices=list(FONTES))
    ap.add_argument("--sem-controle", action="store_true", help="pula o controle negativo (mais rapido)")
    ap.add_argument("--sem-mlflow", action="store_true", help="nao registra no MLflow (o padrao registra)")
    a = ap.parse_args()
    s = executar(a.fonte, com_controle=not a.sem_controle, com_mlflow=not a.sem_mlflow)
    print(s["resultado"].metricas.round(3).drop(columns=["tipo"]).to_string(index=False))
    if s["controle"]:
        print(f"Controle negativo: AUC media {s['controle']['auc_media']:.3f} (esperado perto de 0,5)")
    if s["mlflow_run_id"]:
        print(f"MLflow: run {s['mlflow_run_id']} (ver: mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db)")
    print(f"Execucao {s['id_execucao']} gravada. Previsao para {s['mes_previsto']}: "
          f"{int(s['previsao']['risco_alto'].sum())} de {len(s['previsao'])} equipes em risco alto.")
