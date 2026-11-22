"""Gestao de usuarios pelo administrador. A escrita passa por app.fn_gerenciar_usuario (migracao 010), que reconfere no banco
se quem pede e admin ativo, valida e-mail e papel, protege o ultimo admin e grava em app.log_usuario."""
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError


class UsuarioInvalido(Exception):
    """Pedido recusado pelo banco (sem permissao, e-mail ou papel invalido, ultimo admin)."""


def listar(engine: Engine) -> list[dict]:
    with engine.connect() as con:
        return [dict(r) for r in con.execute(text(
            "SELECT email, papel, ativo, criado_em FROM app.usuario_papel ORDER BY ativo DESC, papel, email")).mappings()]


def salvar(engine: Engine, admin_email: str, email: str, papel: str, ativo: bool = True) -> None:
    try:
        with engine.begin() as con:
            con.execute(text("SELECT app.fn_gerenciar_usuario(:a, :e, :p, :t)"),
                        {"a": admin_email, "e": email, "p": papel, "t": ativo})
    except DBAPIError as erro:
        mensagem = str(getattr(erro.orig, "diag", None) and erro.orig.diag.message_primary or erro.orig).splitlines()[0]
        raise UsuarioInvalido(mensagem) from erro
