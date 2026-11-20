import pandas as pd
import streamlit as st

from src.app import dados
from src.app.estatistica import formatar_numero
from src.core.conciliacao import ABERTO, BATE, CONHECIDA, EXTERNA, METODO, ROTULOS

st.caption("Cada número do relatório de validação, ao lado do número que o pipeline obtém dos órgãos (IBGE, Dados Recife). "
           "Serve para responder, linha a linha, \"de onde vem esse número?\".")

tabela = dados.conciliacao()
contagem = tabela["situacao"].value_counts()
with st.container(horizontal=True):
    st.metric("Bate", int(contagem.get(BATE, 0)), border=True, help="O número do relatório é igual ao da fonte.")
    st.metric("Diferença conhecida", int(contagem.get(CONHECIDA, 0)), border=True, help="Há diferença, com causa explicada.")
    st.metric("Em aberto", int(contagem.get(ABERTO, 0)), border=True, help="Há diferença ou dúvida sem resposta confirmada.")
    st.metric("Método diferente", int(contagem.get(METODO, 0)), border=True, help="O relatório usou outro método, por escolha.")
    st.metric("Referência externa", int(contagem.get(EXTERNA, 0)), border=True, help="Parâmetro de publicação, que não vem de API.")

abertos = tabela[tabela["situacao"] == ABERTO]
if len(abertos):
    with st.container(border=True):
        st.markdown("**Perguntas para o professor**")
        for r in abertos.itertuples():
            st.markdown(f"- **{r.indicador}:** {r.nota or 'sem explicação registrada'}")

st.subheader("Linha a linha")
blocos = list(dict.fromkeys(tabela["bloco"]))
escolha = st.pills("Bloco", blocos, selection_mode="multi", default=blocos, key="conc_blocos")
situacoes = st.pills("Situação", [ROTULOS[s] for s in ROTULOS], selection_mode="multi", default=[ROTULOS[s] for s in ROTULOS], key="conc_sit")
vista = tabela[tabela["bloco"].isin(escolha) & tabela["situacao"].map(ROTULOS).isin(situacoes)]


def _diferenca(v):
    if pd.isna(v):
        return "—"
    return "0" if v == 0 else ("+" if v > 0 else "") + formatar_numero(v)


vista = vista.assign(professor=vista["professor"].map(formatar_numero), fonte=vista["fonte"].map(formatar_numero),
                     diferenca=vista["diferenca"].map(_diferenca))
st.dataframe(
    vista.assign(situacao=vista["situacao"].map(ROTULOS))[["bloco", "indicador", "professor", "fonte", "diferenca", "situacao", "origem", "nota"]]
        .rename(columns={"bloco": "Bloco", "indicador": "Indicador", "professor": "Relatório", "fonte": "Fonte extraída", "diferenca": "Diferença",
                         "situacao": "Situação", "origem": "Origem da fonte", "nota": "Observação"}),
    hide_index=True, alt="Comparação entre cada número do relatório do professor e o número obtido da fonte pública",
    column_config={"Observação": st.column_config.TextColumn(width="large")})
st.download_button("Baixar conciliação (CSV)", tabela.to_csv(index=False).encode("utf-8"), "conciliacao_relatorio.csv", "text/csv",
                   icon=":material/download:")

st.subheader("População por Distrito Sanitário")
st.caption("Fonte: Censo 2022 agregado por bairro (IBGE, 94 bairros) e mapeamento bairro → distrito (Dados Recife). "
           "As faixas etárias são de 5 anos: o 18+ é aproximado por 20+ mais 40% da faixa 15–19.")
pop = dados.populacao_distrito()
pop = pop.assign(populacao=pop["populacao"].map(formatar_numero), adultos_18_aprox=pop["adultos_18_aprox"].map(formatar_numero),
                 pct_pretos_pardos=pop["pct_pretos_pardos"].map(lambda v: formatar_numero(v, 1)))
st.dataframe(
    pop.rename(columns={"distrito_sanitario_codigo": "Distrito", "bairros": "Bairros", "populacao": "População", "adultos_18_aprox": "Adultos 18+ (aprox.)",
                        "pct_pretos_pardos": "Pretos e pardos (%)"})[["Distrito", "Bairros", "População", "Adultos 18+ (aprox.)", "Pretos e pardos (%)"]],
    hide_index=True, alt="População, adultos e percentual de pretos e pardos por Distrito Sanitário, Censo 2022")
st.caption("O percentual de pretos e pardos varia de forma relevante entre distritos. O relatório aplicou o valor do Recife inteiro a todos "
           "por falta de fonte; hoje há fonte.")
