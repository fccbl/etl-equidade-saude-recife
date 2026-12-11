"""Identidade e papel do usuario (analista, admin ou super_admin).

Producao: login OIDC (st.login) configurado em [auth] do secrets.toml; o papel vem de app.usuario_papel e o app
exige login ANTES de mostrar qualquer pagina (portao em `exigir_login`).
Acesso de demonstracao (migracao 020): usuario e senha, sem Google, para quem nao consegue usar o login institucional.
A conta tem validade e sessao unica (um login novo encerra o anterior); a sessao e reconferida no banco a cada
interacao, entao desativar a conta tira o acesso na hora. O papel vem de app.usuario_papel pelo identificador interno.
Desenvolvimento: com EQUIDADOS_MODO_DEV=1 e sem login, o desenvolvedor escolhe um e-mail cadastrado na barra lateral.
Isso NAO e autenticacao e e recusado em producao. A autorizacao REAL da importacao e refeita no servico
(exigir_admin), nao nesta tela.
"""
from dataclasses import dataclass

import streamlit as st
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.core import acesso_demo as demo
from src.core import papeis
from src.core.config import em_producao, modo_dev
from src.core.datasource import obter_engine


FONTE_BASE = "api"          # app.usuario_papel e global; a conexao so precisa de um schema que sempre existe (nunca o mock)
_TOKEN, _USUARIO_DEMO, _ENCERRADA = "_demo_token", "_demo_usuario", "_demo_encerrada"


@dataclass(frozen=True)
class Usuario:
    email: str
    papel: str            # ver src/core/papeis.py
    modo_dev: bool = False
    demo: bool = False    # entrou pelo acesso de demonstracao (usuario e senha)

    @property
    def e_admin(self) -> bool:
        return self.papel in (papeis.ADMIN, papeis.SUPER_ADMIN)

    def pode(self, permissao: str) -> bool:
        return papeis.pode(self.papel, permissao, demo=self.demo or demo.e_demo(self.email))


def _papel_do_email(email: str) -> str | None:
    with obter_engine(FONTE_BASE, "v2_leitura").connect() as con:
        linha = con.execute(text("SELECT papel FROM app.usuario_papel WHERE lower(email) = lower(:e) AND ativo"),
                            {"e": email}).first()
    return linha[0] if linha else None


def _emails_cadastrados() -> list[str]:
    with obter_engine(FONTE_BASE, "v2_leitura").connect() as con:
        return [r[0] for r in con.execute(text("SELECT email FROM app.usuario_papel WHERE ativo ORDER BY papel, email"))]


def email_logado() -> str | None:
    """E-mail verificado pelo provedor OIDC, ou None."""
    try:
        return st.user.email if st.user.is_logged_in else None
    except Exception:           # [auth] nao configurado
        return None


class BancoIndisponivel(RuntimeError):
    pass


def _chamar(papel_db: str, sql: str, params: dict):
    # O erro do driver traz o SQL e os parametros (hash da senha, token da sessao): nunca deixa-lo chegar a tela.
    try:
        with obter_engine(FONTE_BASE, papel_db).begin() as con:
            return con.execute(text(sql), params).scalar()
    except SQLAlchemyError:
        raise BancoIndisponivel("Falha ao consultar o acesso de demonstração no banco.") from None


def demo_disponivel() -> bool:
    try:
        return bool(_chamar("v2_leitura", "SELECT app.fn_demo_disponivel()", {}))
    except Exception:           # banco sem a migracao 020: o formulario simplesmente nao aparece
        return False


def entrar_demo(usuario: str, senha: str) -> str | None:
    """Confere usuario e senha no banco; devolve o token da sessao nova ou None."""
    try:
        usuario = demo.normalizar_usuario(usuario)
    except demo.UsuarioDemoInvalido:
        return None
    sal = _chamar("v2_leitura", "SELECT app.fn_demo_sal(:u)", {"u": usuario})
    return _chamar("v2_importador", "SELECT app.fn_demo_entrar(:u, :h)", {"u": usuario, "h": demo.hash_senha(senha or "", sal)})


def sessao_demo(usuario: str, token: str) -> str | None:
    """Identificador interno se a sessao ainda e a atual da conta (e a conta esta ativa e no prazo); senao None."""
    return _chamar("v2_leitura", "SELECT app.fn_demo_sessao(:u, :t)", {"u": usuario, "t": token})


def sair_demo() -> None:
    usuario, token = st.session_state.pop(_USUARIO_DEMO, None), st.session_state.pop(_TOKEN, None)
    if usuario and token:
        _chamar("v2_importador", "SELECT app.fn_demo_sair(:u, :t)", {"u": usuario, "t": token})


def _email_da_sessao_demo() -> str | None:
    token = st.session_state.get(_TOKEN)
    if not token:
        return None
    email = sessao_demo(st.session_state.get(_USUARIO_DEMO, ""), token)
    if email is None:           # entrou em outro lugar, foi desativada ou venceu
        st.session_state.pop(_TOKEN, None)
        st.session_state.pop(_USUARIO_DEMO, None)
        st.session_state[_ENCERRADA] = True
    return email


def usuario_atual() -> Usuario | None:
    """Retorna o usuario ou None (visitante, ou e-mail sem papel cadastrado)."""
    email = email_logado()
    dev = False
    if email is None:
        email_demo = _email_da_sessao_demo()
        if email_demo:
            papel = _papel_do_email(email_demo)
            return Usuario(email_demo, papel, demo=True) if papel else None
    if email is None and modo_dev():
        opcoes = ["(visitante)"] + _emails_cadastrados()
        # O estado de um widget pode ser descartado ao trocar de pagina; a escolha fica numa chave propria do session_state
        # e e reaplicada como valor inicial, entao o usuario de teste nao "vira visitante" ao navegar.
        guardada = st.session_state.get("_dev_email_escolhido", "(visitante)")
        escolha = st.sidebar.selectbox("Entrar como (somente desenvolvimento)", opcoes, key="dev_email",
                                       index=opcoes.index(guardada) if guardada in opcoes else 0)
        st.session_state["_dev_email_escolhido"] = escolha
        email, dev = (None if escolha == "(visitante)" else escolha), True
    if email is None:
        return None
    papel = _papel_do_email(email)
    return Usuario(email, papel, dev) if papel else None


def exigir_login(usuario: Usuario | None) -> None:
    """Em producao, interrompe o app para quem nao estiver logado E autorizado. Em desenvolvimento nao bloqueia."""
    if not em_producao() or usuario is not None:
        return
    st.title("EquiDados", icon=":material/health_metrics:")
    if st.session_state.pop(_ENCERRADA, False):
        st.warning("A sessão de demonstração foi encerrada: a conta entrou em outro lugar, foi desativada ou venceu.",
                   icon=":material/logout:")
    if email_logado() is None:
        st.info("Entre com a sua conta institucional para acessar o painel de equidade em saúde do Recife.",
                icon=":material/lock:", title="Acesso restrito")
        if st.button("Entrar", type="primary", icon=":material/login:"):
            try:
                st.login()
            except Exception:
                st.error("O login não está configurado neste ambiente. Avise a equipe técnica.", icon=":material/error:")
        if demo_disponivel():
            _formulario_demo()
    else:
        st.error(f"A conta {email_logado()} não está autorizada. Peça a um administrador do projeto para cadastrá-la.",
                 icon=":material/block:", title="Acesso não autorizado")
        st.button("Sair", on_click=st.logout, icon=":material/logout:")
    st.stop()


def _formulario_demo() -> None:
    """Usuario e senha da conta de demonstracao. So aparece quando ha conta ativa e no prazo."""
    with st.expander("Acesso de demonstração (usuário e senha)", icon=":material/key:"):
        with st.form("form_demo", border=False, enter_to_submit=True):
            usuario = st.text_input("Usuário", key="demo_campo_usuario", autocomplete="username")
            senha = st.text_input("Senha", type="password", key="demo_campo_senha", autocomplete="current-password")
            enviar = st.form_submit_button("Entrar na demonstração", icon=":material/login:")
        if enviar:
            try:
                token = entrar_demo(usuario, senha)
            except BancoIndisponivel:
                st.error("O acesso de demonstração está indisponível no momento. Tente de novo em instantes.",
                         icon=":material/error:")
                return
            if token:
                st.session_state[_TOKEN] = token
                st.session_state[_USUARIO_DEMO] = demo.normalizar_usuario(usuario)
                st.rerun()
            st.error("Usuário ou senha inválidos, ou acesso de demonstração vencido. Depois de 5 tentativas erradas, "
                     "espere 1 minuto.", icon=":material/error:")
