"""Cadastro de usuarios autorizados."""
import os

import pytest

from src.db import usuarios

BANCO = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
EMAIL = "usuario.cli@exemplo.invalid"


@pytest.mark.parametrize("email", ["sem-arroba", "a@b", "a b@c.org", ""])
def test_rejeita_email_invalido(email):
    with pytest.raises(ValueError, match="E-mail"):
        usuarios.adicionar(email, "analista")


def test_rejeita_papel_invalido():
    with pytest.raises(ValueError, match="Papel"):
        usuarios.adicionar(EMAIL, "administrador")


@BANCO
def test_adicionar_promover_desativar_e_entrar_no_app():
    from sqlalchemy import text
    from src.app.acesso import _papel_do_email
    from src.core.datasource import obter_engine
    try:
        usuarios.adicionar("  Usuario.CLI@Exemplo.INVALID ", "analista")                 # normaliza caixa e espacos
        assert _papel_do_email(EMAIL) == "analista"
        usuarios.adicionar(EMAIL, "gerente")                                              # promover (upsert)
        assert _papel_do_email(EMAIL) == "gerente"
        assert sum(1 for u in usuarios.listar() if u["email"] == EMAIL) == 1
        assert usuarios.desativar(EMAIL) is True
        assert _papel_do_email(EMAIL) is None                                             # inativo nao entra
        assert usuarios.desativar("nao.existe@exemplo.invalid") is False
    finally:
        with obter_engine("api").begin() as con:
            con.execute(text("DELETE FROM app.usuario_papel WHERE email = :e"), {"e": EMAIL})
