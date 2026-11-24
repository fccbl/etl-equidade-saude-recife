"""Popula um MLflow com o experimento do EquiDados SEM banco: usa as equipes do CNES guardadas em data/bronze.

E o que a imagem Docker do MLflow roda ao ser construida (Dockerfile.mlflow), para o servidor ja nascer com o experimento,
as metricas e os modelos no Model Registry. Reproduz o mesmo pipeline da fonte "mock" (cenario base, semente 2026, equipes
ESF ativas do CNES), entao os numeros batem com os do app.

Uso:  MLFLOW_TRACKING_URI=sqlite:///mlflow.db python -m src.ml.semear_mlflow
"""
import json
from pathlib import Path

import pandas as pd

from src.ml.executar import controle_negativo
from src.ml.modelo import CAPACIDADE, SEMENTE, VERSAO_MODELO, avaliar, prever_proximo_mes
from src.ml.painel import construir_painel, de_gerador
from src.ml import rastreio
from src.mock_service.gerador import gerar
from params import modelo_aula09 as P

BRONZE_CNES = Path(__file__).resolve().parents[2] / "data" / "bronze" / "cnes"


def _mais_recente(prefixo: str) -> list[dict]:
    arquivos = sorted(BRONZE_CNES.glob(f"{prefixo}_*.json"))
    return json.loads(arquivos[-1].read_text(encoding="utf-8"))


def equipes_esf_ativas() -> pd.DataFrame:
    """Mesmo recorte de api.v_equipes: ESF sem data de desativacao, com distrito sanitario."""
    distrito = {u["cnes"]: u.get("coDistritoSanitario") for u in _mais_recente("estabelecimentos_detalhe_recife")}
    linhas = [{"codigo_equipe": e["coEquipe"], "cnes_unidade": e["_cnes_unidade"],
               "distrito_sanitario_codigo": distrito.get(e["_cnes_unidade"])}
              for e in _mais_recente("equipes_recife")
              if str(e.get("dsEquipe", "")).startswith("ESF") and not e.get("dtDesativacao")]
    return pd.DataFrame(linhas).dropna(subset=["distrito_sanitario_codigo"]).reset_index(drop=True)


def semear_comparacao() -> None:
    """Experimentos da Entrega 2: validacao cruzada, busca de hiperparametros, holdout e KPI justo (dataset em data/ml, sem banco)."""
    from src.ml import comparar_modelos, kpi_justo
    comparar_modelos.registrar_mlflow(comparar_modelos.comparar())
    kpi_justo.registrar_mlflow(kpi_justo.contexto_mensal(), ["2026-07", "2026-08"])


def semear() -> str:
    equipes = equipes_esf_ativas()
    painel = construir_painel(de_gerador(gerar(equipes, "base", SEMENTE).atendimentos))
    res = avaliar(painel)
    previsao = prever_proximo_mes(painel, res.modelo_final, res.colunas)
    mes = (pd.Period(sorted(painel.meta["mes"].unique())[-1], freq="M") + 1).strftime("%Y-%m")
    saida = {"fonte": "mock", "resultado": res, "previsao": previsao, "mes_previsto": mes, "controle": controle_negativo(equipes)}
    parametros = {"capacidade": CAPACIDADE, "semente": SEMENTE, "versao_parametros": P.VERSAO_PARAMETROS,
                  "alvo": "indice composto do mes seguinte < 0,50"}
    return rastreio.registrar_execucao(saida, VERSAO_MODELO, parametros,
                                       {"sintetico": True, "origem": "semear_mlflow (equipes do CNES em data/bronze, sem banco)"})


if __name__ == "__main__":
    print("run", semear())
    semear_comparacao()
    print("experimentos da comparacao de modelos e do KPI justo registrados")
