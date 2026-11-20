import pandas as pd
import streamlit as st

from src.agent import consultor
from src.app import ui

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

st.caption("Pergunte em português. Um modelo de linguagem local (Ollama, sem API paga) escreve a consulta; o sistema só executa "
           "**SELECT** sobre as views da fonte escolhida, em modo somente leitura. Confira sempre o SQL mostrado.")

EXEMPLOS = ["Quantos atendimentos há em cada distrito sanitário?",
            "Qual a taxa de pergunta de orientação sexual por tipo de profissional, entre maiores de 10 anos?",
            "Quais as 5 equipes com menor completude de raça/cor?"]
with st.container(horizontal=True):
    for i, ex in enumerate(EXEMPLOS):
        if st.button(ex, key=f"ag_ex_{i}", icon=":material/lightbulb:"):
            st.session_state["ag_pergunta"] = ex

pergunta = st.chat_input("Pergunte sobre os dados")
pergunta = pergunta or st.session_state.pop("ag_pergunta", None)

if pergunta:
    with st.chat_message("user"):
        st.write(pergunta)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Consultando..."):
                r = consultor.responder(fonte, pergunta)
        except consultor.ConsultaInsegura as ex:
            st.warning(f"A consulta gerada foi bloqueada por segurança: {ex} Tente reformular a pergunta.", icon=":material/shield:")
        except ModuleNotFoundError:
            st.error("O pacote `ollama` não está instalado neste ambiente.", icon=":material/error:")
        except Exception as ex:   # modelo indisponivel, SQL invalido, tempo limite...
            st.error("Não consegui responder. Verifique se o Ollama está rodando e se o modelo foi baixado "
                     f"(`ollama pull {consultor.MODELO}`), ou reformule a pergunta.", icon=":material/error:", title="Falha na consulta")
            st.caption(f"Detalhe técnico: {type(ex).__name__}")
        else:
            if r["texto"]:
                st.write(r["texto"])
            else:
                st.dataframe(pd.DataFrame(r["linhas"], columns=r["colunas"]), hide_index=True,
                             alt="Resultado da consulta em linguagem natural")
                if len(r["linhas"]) >= consultor.LIMITE_LINHAS:
                    st.caption(f"Mostrando as primeiras {consultor.LIMITE_LINHAS} linhas.")
            with st.expander("SQL executado"):
                st.code(r["sql"], language="sql")
            if dados_sinteticos := fonte == "mock":
                st.caption("Dado simulado: não representa a realidade do Recife.")
