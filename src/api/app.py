"""API de leitura /v1 do EquiDados (somente agregados; nenhuma linha individual sai daqui).

Rodar:  uvicorn src.api.app:app --reload      Docs: http://127.0.0.1:8000/docs
Acesso: cabecalho X-API-Key (chave criada com `python -m src.api.cli criar`). /v1/saude e aberto.
Fontes: so as habilitadas em EQUIDADOS_FONTES; sem ?fonte= usa a fonte padrao.
CORS: EQUIDADOS_API_ORIGENS (lista separada por virgula) libera a tela web do cliente.
"""
import os

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader

from src.api import chaves, consultas
from src.core.config import fonte_padrao, fontes_habilitadas
from src.core.datasource import obter_engine

VERSAO = "1.0.0"
cabecalho_chave = APIKeyHeader(name="X-API-Key", auto_error=False)

app = FastAPI(title="EquiDados API", version=VERSAO,
              description="Agregados de equidade em saude (Recife). Contagens pequenas sao suprimidas (LGPD).")

origens = [o.strip() for o in os.getenv("EQUIDADOS_API_ORIGENS", "").split(",") if o.strip()]
if origens:
    app.add_middleware(CORSMiddleware, allow_origins=origens, allow_methods=["GET"], allow_headers=["X-API-Key"])


def exigir_leitura(chave: str | None = Security(cabecalho_chave)) -> None:
    """Dependencia de autenticacao. Em testes pode ser sobrescrita (dependency_overrides)."""
    escopos = chaves.validar(obter_engine("api", "v2_leitura"), chave)
    if escopos is None:
        raise HTTPException(401, "Chave de API ausente ou invalida.", headers={"WWW-Authenticate": "ApiKey"})
    if chaves.ESCOPO_LEITURA not in escopos:
        raise HTTPException(403, "A chave nao tem o escopo de leitura.")


def fonte_valida(fonte: str | None = Query(None, description="api, mock ou pec (padrao: a fonte padrao do servico)")) -> str:
    fonte = fonte or fonte_padrao()
    if fonte not in fontes_habilitadas():
        raise HTTPException(404, f"Fonte indisponivel: {fonte!r}. Disponiveis: {fontes_habilitadas()}")
    return fonte


@app.get("/v1/saude", tags=["servico"])
def saude() -> dict:
    return {"status": "ok", "versao": VERSAO}


v1 = APIRouter(prefix="/v1", dependencies=[Depends(exigir_leitura)])


@v1.get("/fontes", tags=["dados"])
def fontes() -> list[dict]:
    return [consultas.fonte_info(f) | {"padrao": f == fonte_padrao()} for f in fontes_habilitadas()]


@v1.get("/territorio", tags=["dados"])
def territorio(fonte: str = Depends(fonte_valida)) -> dict:
    return consultas.fonte_info(fonte) | consultas.territorio(fonte)


@v1.get("/resumo", tags=["dados"])
def resumo(fonte: str = Depends(fonte_valida)) -> dict:
    return consultas.fonte_info(fonte) | consultas.resumo(fonte)


@v1.get("/distritos", tags=["dados"])
def distritos(fonte: str = Depends(fonte_valida)) -> dict:
    return consultas.fonte_info(fonte) | {"minimo_n": consultas.MIN_N, "distritos": consultas.distritos(fonte)}


@v1.get("/equipes", tags=["dados"])
def equipes(fonte: str = Depends(fonte_valida), distrito: str | None = None) -> dict:
    return consultas.fonte_info(fonte) | {"minimo_n": consultas.MIN_N, "equipes": consultas.equipes(fonte, distrito)}


@v1.get("/risco", tags=["dados"])
def risco(fonte: str = Depends(fonte_valida)) -> dict:
    r = consultas.risco(fonte)
    if r is None:
        raise HTTPException(404, "Nenhuma execucao do modelo de risco para esta fonte.")
    return consultas.fonte_info(fonte) | r


@v1.get("/atualizacoes", tags=["dados"])
def atualizacoes() -> list[dict]:
    return consultas.atualizacoes()


app.include_router(v1)
