"""Chaves de API: formato eqd_<prefixo>_<segredo>. No banco fica so o hash (a chave e aleatoria e longa, SHA-256 basta)."""
import hashlib
import hmac
import secrets

from sqlalchemy import text
from sqlalchemy.engine import Engine

ESCOPO_LEITURA = "leitura"
ESCOPOS = (ESCOPO_LEITURA,)


def _hash(chave: str) -> str:
    return hashlib.sha256(chave.encode()).hexdigest()


def criar(engine: Engine, nome: str, criado_por: str, escopos: tuple[str, ...] = (ESCOPO_LEITURA,)) -> str:
    """Cria a chave e devolve o texto completo (nao e guardado: mostre uma vez)."""
    nome = nome.strip()
    if not nome:
        raise ValueError("Informe um nome para a chave.")
    if not escopos or any(e not in ESCOPOS for e in escopos):
        raise ValueError(f"Escopos validos: {list(ESCOPOS)}")
    prefixo, segredo = secrets.token_hex(4), secrets.token_urlsafe(32)
    chave = f"eqd_{prefixo}_{segredo}"
    with engine.begin() as con:
        con.execute(text(
            "INSERT INTO app.api_chave (nome, prefixo, hash, escopos, criado_por) VALUES (:n, :p, :h, :e, :c)"),
            {"n": nome, "p": prefixo, "h": _hash(chave), "e": list(escopos), "c": criado_por})
    return chave


def revogar(engine: Engine, prefixo: str) -> bool:
    with engine.begin() as con:
        return con.execute(text("UPDATE app.api_chave SET ativo = false WHERE prefixo = :p AND ativo"), {"p": prefixo}).rowcount > 0


def listar(engine: Engine) -> list[dict]:
    with engine.connect() as con:
        return [dict(r) for r in con.execute(text(
            "SELECT prefixo, nome, escopos, ativo, criado_por, criado_em FROM app.api_chave ORDER BY id_chave")).mappings()]


def validar(engine: Engine, chave: str | None) -> list[str] | None:
    """Escopos da chave se valida e ativa; None caso contrario."""
    partes = (chave or "").split("_", 2)
    if len(partes) != 3 or partes[0] != "eqd":
        return None
    with engine.connect() as con:
        linha = con.execute(text("SELECT hash, escopos, ativo FROM app.api_chave WHERE prefixo = :p"), {"p": partes[1]}).first()
    if linha is None or not linha.ativo or not hmac.compare_digest(linha.hash, _hash(chave)):
        return None
    return list(linha.escopos)
