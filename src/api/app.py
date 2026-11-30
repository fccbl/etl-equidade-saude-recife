"""API de leitura /v1 do EquiDados (somente agregados; nenhuma linha individual sai daqui).

Rodar:  uvicorn src.api.app:app --reload      Docs: http://127.0.0.1:8000/docs
Acesso: cabecalho X-API-Key (chave criada com `python -m src.api.cli criar`). /v1/saude e aberto.
Fontes: so as habilitadas em EQUIDADOS_FONTES; sem ?fonte= usa a fonte padrao.
CORS: EQUIDADOS_API_ORIGENS (lista separada por virgula) libera a tela web do cliente.
"""
import os

from fastapi import APIRouter, Depends, FastAPI, File, HTTPException, Query, Response, Security, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader

from src.api import chaves, consultas
from src.core.config import fonte_padrao, fontes_habilitadas
from src.core.datasource import obter_engine
from src.importer import servico as importador

VERSAO = "1.1.0"
MAX_ARQUIVO_BYTES = 50 * 1024 * 1024        # limite do arquivo de importacao
cabecalho_chave = APIKeyHeader(name="X-API-Key", auto_error=False)

app = FastAPI(title="EquiDados API", version=VERSAO,
              description="Agregados de equidade em saude (Recife). Contagens pequenas sao suprimidas (LGPD).")

origens = [o.strip() for o in os.getenv("EQUIDADOS_API_ORIGENS", "").split(",") if o.strip()]
if origens:
    app.add_middleware(CORSMiddleware, allow_origins=origens, allow_methods=["GET", "POST", "DELETE"], allow_headers=["X-API-Key"])


def exigir_leitura(chave: str | None = Security(cabecalho_chave)) -> None:
    """Dependencia de autenticacao. Em testes pode ser sobrescrita (dependency_overrides)."""
    escopos = chaves.validar(obter_engine("api", "v2_leitura"), chave)
    if escopos is None:
        raise HTTPException(401, "Chave de API ausente ou invalida.", headers={"WWW-Authenticate": "ApiKey"})
    if chaves.ESCOPO_LEITURA not in escopos:
        raise HTTPException(403, "A chave nao tem o escopo de leitura.")


def exigir_importacao(chave: str | None = Security(cabecalho_chave)) -> str:
    """Autentica a chave com escopo `importar` e devolve o e-mail do administrador em nome de quem ela age.
    O servico de importacao ainda confere no banco se esse e-mail e de um admin ATIVO."""
    cred = chaves.credencial(obter_engine("api", "v2_leitura"), chave)
    if cred is None:
        raise HTTPException(401, "Chave de API ausente ou invalida.", headers={"WWW-Authenticate": "ApiKey"})
    if chaves.ESCOPO_IMPORTAR not in cred["escopos"] or not cred["usuario_email"]:
        raise HTTPException(403, "A chave nao tem o escopo de importacao.")
    return cred["usuario_email"]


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


# ------------------------------------------------------------------ importacao (escopo `importar`)
lotes = APIRouter(prefix="/v1/lotes", tags=["importacao"])


def engine_importacao():
    """Login do importador no schema pec. So existe se a fonte pec estiver habilitada."""
    if "pec" not in fontes_habilitadas():
        raise HTTPException(404, "A importacao do PEC nao esta habilitada neste servico.")
    return obter_engine("pec", "v2_importador")


def traduzir(erro: importador.ErroImportacao) -> HTTPException:
    if isinstance(erro, importador.PermissaoNegada):
        return HTTPException(403, str(erro))
    return HTTPException(409, str(erro))            # lote em andamento, invalido ou em estado errado


@lotes.get("")
def listar_lotes(usuario: str = Depends(exigir_importacao), engine=Depends(engine_importacao), limite: int = Query(50, ge=1, le=200)) -> list[dict]:
    return importador.listar_lotes(engine, limite)


@lotes.post("", status_code=201)
def enviar_lote(resposta: Response, arquivo: UploadFile = File(..., description="CSV UTF-8 desidentificado (docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md)"),
                usuario: str = Depends(exigir_importacao), engine=Depends(engine_importacao)) -> dict:
    """Recebe e VALIDA o arquivo. Nada e publicado: use POST /v1/lotes/{id}/publicar. 201 validado, 409 duplicado, 422 rejeitado."""
    conteudo = arquivo.file.read(MAX_ARQUIVO_BYTES + 1)
    if len(conteudo) > MAX_ARQUIVO_BYTES:
        raise HTTPException(413, f"Arquivo maior que {MAX_ARQUIVO_BYTES // (1024 * 1024)} MB.")
    try:
        resultado = importador.receber_arquivo(engine, conteudo, arquivo.filename or "arquivo.csv", usuario)
    except importador.ErroImportacao as erro:
        raise traduzir(erro) from erro
    if resultado.get("duplicado"):
        resposta.status_code = 409
    elif resultado["status"] == "rejeitado":
        resposta.status_code = 422
    return resultado


@lotes.post("/{id_lote}/publicar")
def publicar_lote(id_lote: int, usuario: str = Depends(exigir_importacao), engine=Depends(engine_importacao)) -> dict:
    try:
        return importador.publicar_lote(engine, id_lote, usuario)
    except importador.ErroImportacao as erro:
        raise traduzir(erro) from erro


@lotes.post("/{id_lote}/reverter", status_code=204)
def reverter_lote(id_lote: int, usuario: str = Depends(exigir_importacao), engine=Depends(engine_importacao)) -> Response:
    try:
        importador.reverter_lote(engine, id_lote, usuario)
    except importador.ErroImportacao as erro:
        raise traduzir(erro) from erro
    return Response(status_code=204)


@lotes.delete("/{id_lote}", status_code=204)
def descartar_lote(id_lote: int, usuario: str = Depends(exigir_importacao), engine=Depends(engine_importacao)) -> Response:
    """Descarta um lote VALIDADO que nao sera publicado."""
    try:
        importador.descartar_lote(engine, id_lote, usuario)
    except importador.ErroImportacao as erro:
        raise traduzir(erro) from erro
    return Response(status_code=204)


app.include_router(v1)
app.include_router(lotes)
