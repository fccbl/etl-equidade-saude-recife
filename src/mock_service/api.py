"""Servico HTTP do mock (dados SINTETICOS), no formato de um endpoint do PEC.

Rodar:  uvicorn src.mock_service.api:app --reload
Docs :  http://127.0.0.1:8000/docs

Toda resposta de dados leva os cabecalhos X-Sintetico, X-Seed, X-Cenario e X-Versao-Parametros.
"""
from functools import lru_cache

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query, Response
from sqlalchemy import text

from params import modelo_aula09 as P
from src.mock_service.cenarios import CENARIOS
from src.mock_service.gerador import gerar

app = FastAPI(title="EquiDados - Mock do PEC (SINTETICO)", version=P.VERSAO_PARAMETROS,
              description="Atendimentos estatisticos (sinteticos). Nao representam pessoas reais.")

LIMITE_MAXIMO = 5000


def equipes_esf() -> pd.DataFrame:
    """Equipes ESF ativas do schema `api`. Sobrescrevivel em testes (dependency_overrides)."""
    from src.core.datasource import obter_engine
    with obter_engine("api").connect() as con:
        return pd.read_sql(text(
            "SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM v_equipes "
            "WHERE tipo_equipe = 'ESF - EQUIPE DE SAUDE DA FAMILIA' AND data_desativacao IS NULL "
            "AND distrito_sanitario_codigo IS NOT NULL"), con)


@lru_cache(maxsize=8)
def _gerar_cache(chave_equipes: tuple, cenario: str, seed: int):
    equipes = pd.DataFrame(list(chave_equipes), columns=["codigo_equipe", "cnes_unidade", "distrito_sanitario_codigo"])
    racas = None
    if CENARIOS[cenario].raca_territorial:
        from src.core.datasource import obter_engine
        from src.mock_service.territorial import racas_por_distrito
        with obter_engine("api", "v2_leitura").connect() as con:
            racas = racas_por_distrito(con)
    return gerar(equipes, cenario, seed, racas_por_distrito=racas)


@app.get("/mock/v1/cenarios")
def listar_cenarios():
    return [{"nome": c.nome, "descricao": c.descricao} for c in CENARIOS.values()]


@app.get("/mock/v1/parametros")
def parametros():
    return {
        "versao": P.VERSAO_PARAMETROS,
        "hipoteses": {k: {"descricao": d, "valor": v} for k, (d, v) in P.HIPOTESES.items()},
        "probs_genero": P.PROBS_GENERO, "probs_orientacao": P.PROBS_ORIENTACAO,
        "probs_raca": P.PROBS_RACA, "p_deficiencia": P.P_DEFICIENCIA,
        "aviso": "Dados sinteticos: imitam proporcoes, nao pessoas.",
    }


@app.get("/mock/v1/atendimentos")
def atendimentos(response: Response,
                 cenario: str = Query("base"), seed: int = Query(2026),
                 limite: int = Query(1000, ge=1, le=LIMITE_MAXIMO), deslocamento: int = Query(0, ge=0),
                 equipes: pd.DataFrame = Depends(equipes_esf)):
    if cenario not in CENARIOS:
        raise HTTPException(422, f"cenario invalido; use um de {list(CENARIOS)}")
    chave = tuple(map(tuple, equipes.sort_values("codigo_equipe").itertuples(index=False, name=None)))
    res = _gerar_cache(chave, cenario, seed)
    pagina = res.atendimentos.iloc[deslocamento: deslocamento + limite].drop(columns=["_rnd_nascimento"])
    response.headers.update({"X-Sintetico": "true", "X-Seed": str(seed), "X-Cenario": cenario,
                             "X-Versao-Parametros": P.VERSAO_PARAMETROS, "X-Total": str(len(res.atendimentos))})
    corpo = pagina.astype(object).where(pagina.notna(), None)
    corpo["data_hora_atendimento"] = pagina["data_hora_atendimento"].dt.strftime("%Y-%m-%dT%H:%M:%S")
    return corpo.to_dict(orient="records")
