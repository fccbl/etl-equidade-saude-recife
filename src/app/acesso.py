"""Identidade e papel do usuario (analista ou gerente).

Producao: login OIDC (st.login) configurado em [auth] do secrets.toml; o papel vem de app.usuario_papel.
Desenvolvimento: com EQUIDADOS_MODO_DEV=1 e SEM login configurado, o desenvolvedor escolhe um e-mail
cadastrado na barra lateral. Isso NAO e autenticacao: so existe para testar as telas localmente.
A autorizacao REAL da importacao e refeita no servico (exigir_gerente), nao nesta tela.
"""
import os
from dataclasses import dataclass

import streamlit as st
from sqlalchemy import text

from src.core.datasource import obter_engine


@dataclass(frozen=True)
class Usuario:
    email: str
    papel: str            # 'analista' | 'gerente'
    modo_dev: bool = False

    @property
    def e_gerente(self) -> bool:
        return self.papel == "gerente"


def modo_dev() -> bool:
    return os.getenv("EQUIDADOS_MODO_DEV") == "1"


def _papel_do_email(email: str) -> str | None:
    with obter_engine("mock", "v2_leitura").connect() as con:
        linha = con.execute(text("SELECT papel FROM app.usuario_papel WHERE lower(email) = lower(:e) AND ativo"),
                            {"e": email}).first()
    return linha[0] if linha else None


def _emails_cadastrados() -> list[str]:
    with obter_engine("mock", "v2_leitura").connect() as con:
        return [r[0] for r in con.execute(text("SELECT email FROM app.usuario_papel WHERE ativo ORDER BY papel, email"))]


def _logado_oidc() -> str | None:
    try:
        return st.user.email if st.user.is_logged_in else None
    except Exception:           # [auth] nao configurado
        return None


def usuario_atual() -> Usuario | None:
    """Retorna o usuario ou None (visitante sem papel cadastrado)."""
    email = _logado_oidc()
    dev = False
    if email is None and modo_dev():
        opcoes = ["(visitante)"] + _emails_cadastrados()
        escolha = st.sidebar.selectbox("Entrar como (somente desenvolvimento)", opcoes, key="dev_email")
        email, dev = (None if escolha == "(visitante)" else escolha), True
    if email is None:
        return None
    papel = _papel_do_email(email)
    return Usuario(email, papel, dev) if papel else None
