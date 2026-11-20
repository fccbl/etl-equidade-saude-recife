import streamlit as st

from src.app import ui
from src.core.config import FONTES
from params import modelo_aula09 as P

st.caption("Definições, fontes e limites. Leia antes de usar qualquer número do painel.")

st.subheader("Fontes de dados")
for f in FONTES.values():
    with st.container(border=True):
        st.markdown(f"**{f.rotulo}**" + ("  \n:material/science: *dados sintéticos*" if f.sintetico else ""))
        st.write(f.descricao)

st.subheader("Definições")
st.markdown(ui.DEFINICOES)
st.markdown(
    "- **Menores de 10 anos**: ficam fora da análise de orientação sexual e identidade de gênero (regra da Secretaria); "
    "o banco descarta esses campos automaticamente.\n"
    "- **Comparar distritos**: sempre por taxa, com intervalo de confiança e n mínimo. Contagens absolutas refletem o tamanho do distrito.\n"
    "- **Equipes, não pessoas**: os indicadores apoiam priorização de capacitação e não avaliam profissionais.\n"
    "- **Referência racial**: o Censo 2022 é municipal. Não existe referência oficial por distrito neste painel.")

st.subheader("Como os dados simulados são gerados")
st.markdown(
    "Os atendimentos simulados sorteiam raça/cor, deficiência, orientação sexual e identidade de gênero com proporções "
    "documentadas (PNS 2019, Censo 2022, Spizzirri et al. 2021). Quem pergunta cada campo varia por equipe, distrito, tipo de "
    "profissional e mês. **Imitam proporções, não pessoas**: correlações com idade, renda ou território não existem até serem "
    "modeladas de forma explícita.")
with st.expander(f"Hipóteses do modelo (parâmetros v{P.VERSAO_PARAMETROS})"):
    st.table({"Hipótese": list(P.HIPOTESES), "Descrição": [d for d, _ in P.HIPOTESES.values()]})
    st.caption("Hipóteses sem fonte direta são os primeiros candidatos à análise de sensibilidade.")

st.subheader("Privacidade")
st.markdown("Orientação sexual e deficiência são dados pessoais sensíveis (LGPD, art. 5º, II). O importador aceita somente arquivos "
            "desidentificados e rejeita colunas de identificação. \"Não\" continua sendo uma opção sem custo para quem responde.")
