"""Acesso de demonstracao (usuario e senha, sem Google; migracao 020).

Sem banco: regras da conta e a tela de entrada (com o banco simulado). Com banco (so no banco de TESTE do CI):
senha, sessao unica, bloqueio por tentativas, validade, desativacao e o papel pelo identificador interno.
"""
import os
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, OperationalError
from streamlit.testing.v1 import AppTest

from src.app import acesso
from src.core import acesso_demo as D
from src.core import papeis
from src.db import acesso_demo as cli

COM_BANCO = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")


# ---------- sem banco ----------

def test_identificador_interno_nunca_e_um_email_real():
    assert D.email_interno(" Cliente.Demo ") == "demo-cliente.demo@equidados.invalid"
    assert D.e_demo("demo-x@equidados.invalid") and not D.e_demo("alguem@recife.pe.gov.br")
    for ruim in ("", "ab", "com espaco", "a@b.com", "x" * 41, "-comeca-com-hifen"):
        with pytest.raises(D.UsuarioDemoInvalido):
            D.normalizar_usuario(ruim)


def test_senha_gerada_e_forte_e_o_hash_depende_do_sal():
    s = D.gerar_senha()
    assert len(s) == 16 and s.isalnum() and any(c.isupper() for c in s) and any(c.islower() for c in s) and any(c.isdigit() for c in s)
    assert D.gerar_senha() != s
    assert D.hash_senha("x", "a") == D.hash_senha("x", "a") != D.hash_senha("x", "b")


def test_conta_demo_faz_tudo_menos_cadastrar_usuarios():
    # Super admin de demonstracao: ve tudo, importa e mexe nos dados, mas nao cria nem altera contas (um usuario
    # cadastrado por ela continuaria valendo depois que a conta vencesse).
    for u in (acesso.Usuario("demo-x@equidados.invalid", papeis.SUPER_ADMIN, demo=True),
              acesso.Usuario("demo-x@equidados.invalid", papeis.SUPER_ADMIN)):        # o dominio basta, mesmo sem a marca
        for p in (papeis.VER_TECNICO, papeis.IMPORTAR_DADOS, papeis.GERENCIAR_DADOS):
            assert u.pode(p), p
        assert not u.pode(papeis.GERENCIAR_USUARIOS)
    assert acesso.Usuario("real@exemplo.org", papeis.SUPER_ADMIN).pode(papeis.GERENCIAR_USUARIOS)


def test_tela_usuarios_avisa_a_conta_demo_sem_mostrar_a_lista():
    at = AppTest.from_file(str(Path(__file__).parents[1] / "src/app/paginas/usuarios.py"), default_timeout=30)
    at.session_state["usuario"] = acesso.Usuario("demo-x@equidados.invalid", papeis.SUPER_ADMIN, demo=True)
    at.run()
    assert not at.exception
    assert any("demonstração" in i.value and "contas" in i.value for i in at.info)
    assert not at.text_input and not at.dataframe and not at.error


ENTRAR_DEMO = acesso.entrar_demo


def _tela():
    import streamlit as st

    from src.app import acesso as A
    u = A.usuario_atual()
    A.exigir_login(u)
    st.markdown(f"PAINEL {u.papel} demo={u.demo}")


@pytest.fixture
def banco_simulado(monkeypatch):
    estado = {"token_valido": "tok-1"}
    monkeypatch.setattr(acesso, "em_producao", lambda: True)
    monkeypatch.setattr(acesso, "modo_dev", lambda: False)
    monkeypatch.setattr(acesso, "email_logado", lambda: None)
    monkeypatch.setattr(acesso, "demo_disponivel", lambda: True)
    monkeypatch.setattr(acesso, "entrar_demo", lambda u, s: "tok-1" if (u, s) == ("cliente", "Senha123certa") else None)
    monkeypatch.setattr(acesso, "sessao_demo", lambda u, t: "demo-cliente@equidados.invalid" if t == estado["token_valido"] else None)
    monkeypatch.setattr(acesso, "_papel_do_email", lambda e: "super_admin" if e == "demo-cliente@equidados.invalid" else None)
    return estado


def _entrar(at, usuario, senha):
    at.text_input(key="demo_campo_usuario").input(usuario)
    at.text_input(key="demo_campo_senha").input(senha)
    next(b for b in at.button if "demonstração" in b.label).click()
    return at.run()


def test_tela_de_entrada_aceita_a_senha_certa_e_recusa_a_errada(banco_simulado):
    at = AppTest.from_function(_tela, default_timeout=30).run()
    assert not at.exception
    assert any("demonstração" in e.label for e in at.expander)
    assert not any("PAINEL" in m.value for m in at.markdown)            # nada aparece antes do login
    at = _entrar(at, "cliente", "errada")
    assert any("inválidos" in e.value for e in at.error)
    assert not any("PAINEL" in m.value for m in at.markdown)
    at = _entrar(at, "cliente", "Senha123certa")
    assert any(m.value == "PAINEL super_admin demo=True" for m in at.markdown)


def test_login_em_outro_lugar_encerra_esta_sessao(banco_simulado):
    at = _entrar(AppTest.from_function(_tela, default_timeout=30).run(), "cliente", "Senha123certa")
    assert any("PAINEL" in m.value for m in at.markdown)
    banco_simulado["token_valido"] = "tok-2"                            # a conta entrou em outro navegador
    at.run()
    assert not any("PAINEL" in m.value for m in at.markdown)
    assert any("encerrada" in w.value for w in at.warning)


def test_erro_de_banco_no_login_nao_mostra_detalhes(banco_simulado, monkeypatch):
    # O erro do driver traz o SQL e os parametros (hash da senha, token); a tela so pode mostrar uma mensagem generica.
    def falha(*_):
        raise OperationalError("SELECT app.fn_demo_entrar(:u, :h)", {"h": "HASHSECRETO"}, Exception("conexao caiu"))
    monkeypatch.setattr(acesso, "entrar_demo", ENTRAR_DEMO)                # a funcao real, com o banco falhando
    monkeypatch.setattr(acesso, "obter_engine", falha)
    at = _entrar(AppTest.from_function(_tela, default_timeout=30).run(), "cliente", "Senha123certa")
    assert not at.exception
    textos = " ".join(e.value for e in at.error)
    assert "indisponível" in textos and "HASHSECRETO" not in textos and "fn_demo" not in textos


def test_formulario_some_quando_nao_ha_conta_de_demonstracao(banco_simulado, monkeypatch):
    monkeypatch.setattr(acesso, "demo_disponivel", lambda: False)
    at = AppTest.from_function(_tela, default_timeout=30).run()
    assert not any("demonstração" in e.label for e in at.expander)


# ---------- com banco (TESTE) ----------

USUARIO = "teste-demo"
EMAIL = D.email_interno(USUARIO)
ADM, ANA = "adm.demo@exemplo.invalid", "ana.demo@exemplo.invalid"


@pytest.fixture
def conta():
    from src.core.datasource import obter_engine
    dono = obter_engine("api")

    def limpar():
        with dono.begin() as con:
            con.execute(text("DELETE FROM app.acesso_demo WHERE usuario = :u"), {"u": USUARIO})
            con.execute(text("DELETE FROM app.log_usuario WHERE admin_email = ANY(:l) OR alvo_email = ANY(:l)"), {"l": [ADM, ANA, EMAIL]})
            con.execute(text("DELETE FROM app.usuario_papel WHERE email = ANY(:l)"), {"l": [ADM, ANA, EMAIL]})
    limpar()
    with dono.begin() as con:
        con.execute(text("INSERT INTO app.usuario_papel (email, papel) VALUES (:a, 'super_admin'), (:n, 'analista')"), {"a": ADM, "n": ANA})
    yield dono, cli.criar(USUARIO, "super_admin", 7, ADM)
    limpar()


@COM_BANCO
def test_senha_certa_abre_sessao_com_o_papel_da_conta(conta):
    _, senha = conta
    token = acesso.entrar_demo(USUARIO, senha)
    assert token and acesso.sessao_demo(USUARIO, token) == EMAIL
    assert acesso._papel_do_email(EMAIL) == "super_admin"
    assert acesso.demo_disponivel()


@COM_BANCO
def test_so_uma_sessao_por_vez(conta):
    _, senha = conta
    primeiro = acesso.entrar_demo(USUARIO, senha)
    segundo = acesso.entrar_demo(USUARIO, senha)
    assert acesso.sessao_demo(USUARIO, primeiro) is None
    assert acesso.sessao_demo(USUARIO, segundo) == EMAIL


@COM_BANCO
def test_cinco_erros_bloqueiam_ate_a_senha_certa(conta):
    _, senha = conta
    for _ in range(5):
        assert acesso.entrar_demo(USUARIO, "errada") is None
    assert acesso.entrar_demo(USUARIO, senha) is None                   # bloqueada por 1 minuto


@COM_BANCO
def test_conta_vencida_nao_entra_nem_mantem_sessao(conta):
    dono, senha = conta
    token = acesso.entrar_demo(USUARIO, senha)
    with dono.begin() as con:
        con.execute(text("UPDATE app.acesso_demo SET valido_ate = now() - interval '1 minute' WHERE usuario = :u"), {"u": USUARIO})
    assert acesso.sessao_demo(USUARIO, token) is None
    assert acesso.entrar_demo(USUARIO, senha) is None


@COM_BANCO
def test_desativar_tira_o_acesso_na_hora_e_fica_no_log(conta):
    dono, senha = conta
    token = acesso.entrar_demo(USUARIO, senha)
    assert cli.desativar(USUARIO, ADM)
    assert acesso.sessao_demo(USUARIO, token) is None
    assert acesso.entrar_demo(USUARIO, senha) is None
    with dono.connect() as con:
        log = con.execute(text("SELECT papel_novo, ativo_novo FROM app.log_usuario WHERE alvo_email = :e ORDER BY id_log"), {"e": EMAIL}).all()
    assert [tuple(r) for r in log] == [("super_admin", True), ("super_admin", False)]


@COM_BANCO
def test_hash_guardado_nao_serve_como_senha(conta):
    # Quem lesse a tabela (copia de seguranca, conta dona) nao pode entrar mandando o hash guardado.
    dono, senha = conta
    with dono.connect() as con:
        guardado = con.execute(text("SELECT senha_hash FROM app.acesso_demo WHERE usuario = :u"), {"u": USUARIO}).scalar()
    assert acesso._chamar("v2_importador", "SELECT app.fn_demo_entrar(:u, :h)", {"u": USUARIO, "h": guardado}) is None
    assert acesso.entrar_demo(USUARIO, senha)


@COM_BANCO
def test_conta_demo_nao_cadastra_usuarios(conta):
    dono, _ = conta
    with pytest.raises(DBAPIError, match="demonstra"), dono.begin() as con:
        con.execute(text("SELECT app.fn_gerenciar_usuario(:a, :e, 'super_admin', true)"), {"a": EMAIL, "e": ANA})


@COM_BANCO
def test_conta_demo_pode_importar(conta):
    from src.importer.servico import exigir_admin
    dono, _ = conta
    with dono.connect() as con:
        exigir_admin(con, EMAIL)                                         # nao levanta: a conta testa a importacao


@COM_BANCO
def test_conta_demo_nao_conta_como_super_admin_para_proteger_o_ultimo(conta):
    # Com a conta de demonstracao ativa, o ultimo super admin real ainda nao pode ser removido.
    dono, _ = conta
    with dono.connect() as con:
        tr = con.begin()
        try:
            con.execute(text("UPDATE app.usuario_papel SET ativo = false WHERE papel = 'super_admin' AND email <> ALL(:l)"),
                        {"l": [ADM, EMAIL]})
            with pytest.raises(DBAPIError, match="ultimo super"):
                con.execute(text("SELECT app.fn_gerenciar_usuario(:a, :a, 'analista', true)"), {"a": ADM})
        finally:
            tr.rollback()


@COM_BANCO
def test_login_de_leitura_nao_abre_sessao(conta):
    from src.core.datasource import obter_engine
    with pytest.raises(DBAPIError, match="permission denied"), obter_engine("api", "v2_leitura").connect() as con:
        con.execute(text("SELECT app.fn_demo_entrar(:u, :h)"), {"u": USUARIO, "h": "x"})


@COM_BANCO
def test_sair_encerra_a_sessao(conta):
    _, senha = conta
    token = acesso.entrar_demo(USUARIO, senha)
    acesso._chamar("v2_importador", "SELECT app.fn_demo_sair(:u, :t)", {"u": USUARIO, "t": token})
    assert acesso.sessao_demo(USUARIO, token) is None


@COM_BANCO
def test_so_super_admin_cria_conta_e_o_app_nao_le_a_tabela(conta):
    from src.core.datasource import obter_engine
    with pytest.raises(PermissionError):
        cli.criar("outra-demo", "analista", 7, ANA)
    with pytest.raises(PermissionError):                                # nem a propria conta de demonstracao
        cli.criar("outra-demo", "analista", 7, EMAIL)
    for papel in ("v2_leitura", "v2_importador"):
        with pytest.raises(DBAPIError), obter_engine("api", papel).connect() as con:
            con.execute(text("SELECT senha_hash FROM app.acesso_demo")).all()
