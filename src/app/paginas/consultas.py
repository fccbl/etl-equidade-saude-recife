"""Consulta vw_equidade_distrital (Etapa 04): por distrito, com filtros, indicadores e comparacao com a referencia."""
import altair as alt
import pandas as pd
import streamlit as st

from src.app import dados, exportar, filtros, ui
from src.app.estatistica import formatar_int

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

st.caption("Visão `vw_equidade_distrital`: por distrito sanitário, unidades, equipes, atendimentos, completude de raça/cor e a "
           "comparação do percentual de pretos e pardos observado com a referência do Censo.")

d = dados.equidade_distrital(fonte)
sel = filtros.cascata(d, [("Distrito", "distrito_sanitario_codigo")], "cons")

with st.container(horizontal=True):
    st.metric("Distritos", len(sel), border=True)
    st.metric("Atendimentos", formatar_int(int(sel["total_atendimentos"].sum())), border=True)
    st.metric("Últimos 90 dias", formatar_int(int(sel["atendimentos_ultimos_90_dias"].sum())), border=True,
              help="Atendimentos com data nos 90 dias anteriores a hoje.")
    media = sel["completude_raca_cor_pct"].mean()
    st.metric("Completude de raça/cor (média)", "—" if pd.isna(media) else f"{media:.1f}".replace(".", ",") + "%", border=True)

col1, col2 = st.columns(2)
with col1, st.container(border=True):
    st.subheader("Atendimentos por distrito")
    st.altair_chart(
        alt.Chart(sel).mark_bar().encode(
            x=alt.X("distrito_sanitario_codigo:N", title="Distrito sanitário"), y=alt.Y("total_atendimentos:Q", title="Atendimentos"),
            tooltip=["distrito_sanitario_codigo", "total_atendimentos", "total_equipes"]),
        alt="Total de atendimentos por distrito sanitário")
    ui.legenda("o total de atendimentos registrados em cada distrito sanitário.",
               "barra mais alta = distrito com mais atendimentos.",
               "é volume, não qualidade: distritos com mais equipes têm mais atendimentos só por tamanho.")
with col2, st.container(border=True):
    st.subheader("Pretos e pardos: observado × referência")
    longo = sel.melt(id_vars="distrito_sanitario_codigo",
                     value_vars=["percentual_preto_ou_pardo_observado", "percentual_preto_ou_pardo_referencia"],
                     var_name="medida", value_name="pct").replace(
        {"percentual_preto_ou_pardo_observado": "Observado", "percentual_preto_ou_pardo_referencia": "Referência"})
    st.altair_chart(
        alt.Chart(longo).mark_bar().encode(
            x=alt.X("distrito_sanitario_codigo:N", title="Distrito sanitário"), y=alt.Y("pct:Q", title="% de pretos e pardos"),
            xOffset="medida:N", color=alt.Color("medida:N", title=None), tooltip=["distrito_sanitario_codigo", "medida", "pct"]),
        alt="Percentual de pretos e pardos observado e de referência, por distrito")
    ui.legenda("para cada distrito, o % de pretos e pardos entre os atendimentos com raça/cor registrada (Observado) ao lado do % esperado pelo Censo (Referência).",
               "se as duas barras são parecidas, o cadastro reflete a população; observado bem abaixo da referência sugere sub-registro de raça/cor.",
               "diferença não prova viés: pode ser acaso (poucos atendimentos) ou diferença real entre quem procura a unidade e a população.")
    if sel["referencia_simulada"].any():
        st.caption("A referência de alguns distritos é simulada (sinalizado na coluna *Referência simulada* da tabela).")

st.subheader("Tabela")
RENOMEAR = {"distrito_sanitario_codigo": "Distrito", "total_unidades": "Unidades", "total_equipes": "Equipes",
           "total_atendimentos": "Atendimentos", "atendimentos_ultimos_90_dias": "Últimos 90 dias",
           "registros_com_raca_cor": "Com raça/cor", "completude_raca_cor_pct": "Completude raça/cor",
           "percentual_preto_ou_pardo_observado": "Pretos/pardos observado",
           "percentual_preto_ou_pardo_referencia": "Pretos/pardos referência", "referencia_simulada": "Referência simulada",
           "diferenca_referencia_observado_pontos_percentuais": "Diferença (p.p.)",
           "atendimentos_com_10_anos_ou_mais": "Atend. 10+"}
tabela = sel.rename(columns=RENOMEAR)
st.dataframe(
    tabela,
    hide_index=True, column_config={"Completude raça/cor": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f%%")},
    alt="Indicadores por distrito sanitário")
exportar.botao_excel("Baixar Excel (tabela filtrada)", tabela, "consultas_distritos", fonte, chave="cons_excel")
