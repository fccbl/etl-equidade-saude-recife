"""Identidade e papel do usuario (analista, admin ou super_admin).

Producao: login OIDC (st.login) configurado em [auth] do secrets.toml; o papel vem de app.usuario_papel e o app
exige login ANTES de mostrar qualquer pagina (portao em `exigir_login`).
Desenvolvimento: com EQUIDADOS_MODO_DEV=1 e sem login, o desenvolvedor escolhe um e-mail cadastrado na barra lateral.
Isso NAO e autenticacao e e recusado em producao. A autorizacao REAL da importacao e refeita no servico
(exigir_admin), nao nesta tela.
"""
from dataclasses import dataclass

import streamlit as st
from sqlalchemy import text

from src.core import papeis
from src.core.config import em_producao, modo_dev
from src.core.datasource import obter_engine


FONTE_BASE = "api"          # app.usuario_papel e global; a conexao so precisa de um schema que sempre existe (nunca o mock)


@dataclass(frozen=True)
class Usuario:
    email: str
    papel: str            # ver src/core/papeis.py
    modo_dev: bool = False

    @property
    def e_admin(self) -> bool:
        return self.papel in (papeis.ADMIN, papeis.SUPER_ADMIN)

    def pode(self, permissao: str) -> bool:
        return papeis.pode(self.papel, permissao)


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


def usuario_atual() -> Usuario | None:
    """Retorna o usuario ou None (visitante, ou e-mail sem papel cadastrado)."""
    email = email_logado()
    dev = False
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
    if email_logado() is None:
        st.info("Entre com a sua conta institucional para acessar o painel de equidade em saúde do Recife.",
                icon=":material/lock:", title="Acesso restrito")
        if st.button("Entrar", type="primary", icon=":material/login:"):
            try:
                st.login()
            except Exception:
                st.error("O login não está configurado neste ambiente. Avise a equipe técnica.", icon=":material/error:")
    else:
        st.error(f"A conta {email_logado()} não está autorizada. Peça a um administrador do projeto para cadastrá-la.",
                 icon=":material/block:", title="Acesso não autorizado")
        st.button("Sair", on_click=st.logout, icon=":material/logout:")
    st.stop()
