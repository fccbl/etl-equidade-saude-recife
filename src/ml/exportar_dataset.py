"""Gera o dataset de ML do EquiDados SEM banco e grava em data/ml/ (para o notebook de EDA e a avaliacao da disciplina).

Origem: equipes ESF ativas do CNES (data/bronze) + gerador de atendimentos SINTETICOS (cenario base, semente 2026, parametros
aula09). Sao os mesmos dados da fonte "mock" do app. Nao ha pessoa real nem identificador.

Arquivos:
  data/ml/atendimentos_mock.csv.gz   uma linha por atendimento sintetico (a unidade de observacao dos dados)
  data/ml/painel_equipe_mes.csv      uma linha por equipe x mes: features (so passado), alvo (baixo preenchimento no mes seguinte)

Uso:  python -m src.ml.exportar_dataset
"""
from pathlib import Path

import pandas as pd

from params import modelo_aula09 as P
from src.ml.modelo import SEMENTE
from src.ml.painel import construir_painel, de_gerador
from src.ml.semear_mlflow import equipes_esf_ativas
from src.mock_service.gerador import gerar

PASTA = Path(__file__).resolve().parents[2] / "data" / "ml"
COLUNAS = ["id_atendimento", "codigo_equipe", "distrito_sanitario_codigo", "data_hora_atendimento", "tipo_atendimento",
           "profissional_tipo", "turno_atendimento", "idade", "raca_cor", "tem_deficiencia", "deficiencia_ficha",
           "deseja_informar_orientacao_sexual", "orientacao_sexual", "deseja_informar_identidade_genero", "identidade_genero",
           "nome_social"]


def exportar() -> dict:
    PASTA.mkdir(parents=True, exist_ok=True)
    atend = gerar(equipes_esf_ativas(), "base", SEMENTE).atendimentos
    atend[COLUNAS].to_csv(PASTA / "atendimentos_mock.csv.gz", index=False, compression="gzip")
    p = construir_painel(de_gerador(atend))
    painel = pd.concat([p.meta.drop(columns=["historico", "comp_t"]), p.X, p.y.rename("baixo_preenchimento_mes_seguinte")], axis=1)
    painel.to_csv(PASTA / "painel_equipe_mes.csv", index=False)
    return {"atendimentos": len(atend), "painel": len(painel), "versao_parametros": P.VERSAO_PARAMETROS}


if __name__ == "__main__":
    print(exportar())
