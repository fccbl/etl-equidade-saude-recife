"""Configuracao central da v2: segredos, ambiente e registro das fontes de dados.

Segredos vem, nesta ordem, de: variavel de ambiente, .env, st.secrets (Streamlit Cloud).
Tres conexoes distintas, com privilegios distintos:
  NEON_DATABASE_URL              dono (migracoes, cargas, jobs). NUNCA no app publicado.
  NEON_DATABASE_URL_LEITURA      login do papel v2_leitura   (somente SELECT)
  NEON_DATABASE_URL_IMPORTADOR   login do papel v2_importador (grava somente no schema pec)
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

PAPEL_PARA_VARIAVEL = {"v2_leitura": "NEON_DATABASE_URL_LEITURA", "v2_importador": "NEON_DATABASE_URL_IMPORTADOR"}


@dataclass(frozen=True)
class Fonte:
    """Uma das tres fontes selecionaveis. O nome e tambem o schema no Neon."""
    chave: str
    rotulo: str
    sintetico: bool
    descricao: str


FONTES: dict[str, Fonte] = {
    "api": Fonte("api", "Dados públicos (CNES, IBGE, Dados Recife)", False,
                 "Território e linha de base. Não contém atendimentos."),
    "mock": Fonte("mock", "Dados estatísticos (SINTÉTICOS)", True,
                  "Atendimentos estatísticos (sintéticos), gerados com proporções do Censo/PNS. Não representa pessoas reais."),
    "pec": Fonte("pec", "PEC/e-SUS (importado)", False,
                 "Dado real importado pelo administrador. Sensível (LGPD)."),
}
PREFERENCIA_FONTE_PADRAO = ("mock", "api", "pec")      # a primeira habilitada vira a padrao


def fontes_habilitadas() -> list[str]:
    """Fontes que o app mostra. EQUIDADOS_FONTES="api,pec" (sem 'mock') e a configuracao da versao final: o seletor, as paginas
    e os avisos de dado sintetico somem, e o codigo do mock (src/mock_service) pode ser removido. Padrao: todas."""
    bruto = segredo("EQUIDADOS_FONTES")
    if not bruto:
        return list(FONTES)
    pedidas = [f.strip().lower() for f in bruto.split(",") if f.strip()]
    invalidas = [f for f in pedidas if f not in FONTES]
    if invalidas or not pedidas:
        raise RuntimeError(f"EQUIDADOS_FONTES invalida ({bruto!r}). Use uma lista de {list(FONTES)}, separada por virgula.")
    return [f for f in FONTES if f in pedidas]                    # ordem canonica, sem repeticao


def fonte_padrao() -> str:
    habilitadas = fontes_habilitadas()
    escolhida = (segredo("EQUIDADOS_FONTE_PADRAO") or "").strip().lower()
    if escolhida:
        if escolhida not in habilitadas:
            raise RuntimeError(f"EQUIDADOS_FONTE_PADRAO={escolhida!r} nao esta entre as fontes habilitadas {habilitadas}.")
        return escolhida
    return next(f for f in PREFERENCIA_FONTE_PADRAO if f in habilitadas)


def modulo_academico() -> bool:
    """Paginas Validacao e Conciliacao: existem para a disciplina (comparam com as referencias do professor). Desligue na versao final."""
    return (segredo("EQUIDADOS_MODULO_ACADEMICO") or "1").strip().lower() not in ("0", "false", "nao", "não")


def segredo(nome: str) -> str | None:
    """Variavel de ambiente (inclui .env) ou, se nao houver, st.secrets."""
    valor = os.getenv(nome)
    if valor:
        return valor
    try:
        import streamlit as st
        return st.secrets.get(nome) or None
    except Exception:           # sem secrets.toml, ou fora do Streamlit
        return None


def em_producao() -> bool:
    return (segredo("EQUIDADOS_AMBIENTE") or "desenvolvimento").strip().lower() == "producao"


def modo_dev() -> bool:
    """Escolha de usuario na barra lateral (NAO e autenticacao). Nunca em producao."""
    return segredo("EQUIDADOS_MODO_DEV") == "1" and not em_producao()


def validar_ambiente() -> None:
    """Falha cedo, e de forma explicita, em configuracoes inseguras de producao."""
    fonte_padrao()                                   # valida EQUIDADOS_FONTES e EQUIDADOS_FONTE_PADRAO
    if em_producao() and segredo("EQUIDADOS_MODO_DEV") == "1":
        raise RuntimeError("EQUIDADOS_MODO_DEV=1 nao pode ser usado em producao: remova a variavel.")
    if em_producao() and segredo("NEON_DATABASE_URL"):
        raise RuntimeError("Em producao o app nao deve receber a conexao do DONO do banco (NEON_DATABASE_URL). "
                           "Configure apenas NEON_DATABASE_URL_LEITURA e NEON_DATABASE_URL_IMPORTADOR.")


def database_url(papel: str | None = None) -> str:
    """URL de conexao. `papel=None` = dono (scripts/jobs). Com papel, usa o login dedicado quando configurado."""
    if papel is not None:
        variavel = PAPEL_PARA_VARIAVEL[papel]
        url = segredo(variavel)
        if url:
            return url
        if em_producao():
            raise RuntimeError(f"Em producao defina {variavel} (login do papel {papel}). O app nao usa a conta dona.")
    url = segredo("NEON_DATABASE_URL")
    if not url:
        raise RuntimeError("Defina NEON_DATABASE_URL no .env da v2 (veja .env.example).")
    return url


def usa_login_dedicado(papel: str | None) -> bool:
    """True quando o papel tem login proprio (entao nao precisa de SET ROLE)."""
    return papel is not None and bool(segredo(PAPEL_PARA_VARIAVEL[papel]))
