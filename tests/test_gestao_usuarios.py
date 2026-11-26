"""Gestao de usuarios pelo admin (funcao app.fn_gerenciar_usuario, migracao 010). Precisa de banco de TESTE."""
import os

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src.app import gestao_usuarios as G
from src.core.datasource import obter_engine

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
ADM, ADM2, ANA, NOVO = (f"{n}.gestao@exemplo.invalid" for n in ("adm", "adm2", "ana", "novo"))
TODOS = (ADM, ADM2, ANA, NOVO)


@pytest.fixture()
def ambiente():
    dono, imp = obter_engine("api"), obter_engine("pec", "v2_importador")

    def limpar():
        with dono.begin() as con:
            con.execute(text("DELETE FROM app.log_usuario WHERE admin_email = ANY(:l) OR alvo_email = ANY(:l)"), {"l": list(TODOS)})
            con.execute(text("DELETE FROM app.usuario_papel WHERE email = ANY(:l)"), {"l": list(TODOS)})
    limpar()
    with dono.begin() as con:
        con.execute(text("INSERT INTO app.usuario_papel (email, papel) VALUES (:a, 'super_admin'), (:n, 'analista')"), {"a": ADM, "n": ANA})
    yield dono, imp
    limpar()


def _papel(dono, email):
    with dono.connect() as con:
        return con.execute(text("SELECT papel, ativo FROM app.usuario_papel WHERE email = :e"), {"e": email}).first()


def test_analista_nao_gerencia_usuarios(ambiente):
    dono, imp = ambiente
    with pytest.raises(G.UsuarioInvalido, match="administradores"):
        G.salvar(imp, ANA, NOVO, "analista")
    assert _papel(dono, NOVO) is None


def test_admin_cadastra_promove_desativa_e_fica_no_log(ambiente):
    dono, imp = ambiente
    G.salvar(imp, ADM, "  NOVO.Gestao@Exemplo.INVALID ", "analista")                   # normaliza caixa e espacos
    assert tuple(_papel(dono, NOVO)) == ("analista", True)
    G.salvar(imp, ADM, NOVO, "admin")
    G.salvar(imp, ADM, NOVO, "admin", ativo=False)
    assert tuple(_papel(dono, NOVO)) == ("admin", False)
    with dono.connect() as con:
        log = con.execute(text("SELECT papel_anterior, papel_novo, ativo_novo FROM app.log_usuario WHERE alvo_email = :e ORDER BY id_log"),
                          {"e": NOVO}).all()
    assert [tuple(r) for r in log] == [(None, "analista", True), ("analista", "admin", True), ("admin", "admin", False)]


def test_admin_inativo_perde_o_poder(ambiente):
    dono, imp = ambiente
    G.salvar(imp, ADM, ADM2, "super_admin")
    G.salvar(imp, ADM2, ADM, "analista")                                               # ADM2 rebaixa ADM (ainda ha outro super admin)
    with pytest.raises(G.UsuarioInvalido, match="administradores"):
        G.salvar(imp, ADM, NOVO, "analista")


def test_nao_remove_o_ultimo_admin_nem_aceita_dados_invalidos(ambiente):
    dono, imp = ambiente
    with dono.connect() as con:                                                          # garante que ADM e o unico admin ativo do teste
        outros = con.execute(text("SELECT count(*) FROM app.usuario_papel WHERE papel = 'super_admin' AND ativo AND email <> :e"),
                             {"e": ADM}).scalar()
    if outros == 0:
        with pytest.raises(G.UsuarioInvalido, match="ultimo super administrador"):
            G.salvar(imp, ADM, ADM, "analista")
        with pytest.raises(G.UsuarioInvalido, match="ultimo super administrador"):
            G.salvar(imp, ADM, ADM, "super_admin", ativo=False)
    with pytest.raises(G.UsuarioInvalido, match="E-mail"):
        G.salvar(imp, ADM, "sem-arroba", "analista")
    with pytest.raises(G.UsuarioInvalido, match="Papel"):
        G.salvar(imp, ADM, NOVO, "gerente")


def test_logins_da_aplicacao_nao_escrevem_direto_na_tabela(ambiente):
    _, imp = ambiente
    for sql in ("INSERT INTO app.usuario_papel (email, papel) VALUES ('x@y.invalid', 'admin')",
                "UPDATE app.usuario_papel SET papel = 'admin'", "SELECT * FROM app.log_usuario"):
        with pytest.raises(DBAPIError):
            with imp.begin() as con:
                con.execute(text(sql))


def test_admin_gerente_nao_gerencia_usuarios_nem_se_promove(ambiente):
    dono, imp = ambiente
    G.salvar(imp, ADM, ADM2, "admin")                                                  # o gerente importa dados, mas...
    with pytest.raises(G.UsuarioInvalido, match="super administradores"):
        G.salvar(imp, ADM2, NOVO, "analista")
    with pytest.raises(G.UsuarioInvalido, match="super administradores"):
        G.salvar(imp, ADM2, ADM2, "super_admin")                                       # ...nao pode se promover
    assert tuple(_papel(dono, ADM2)) == ("admin", True)
