"""Consultas avancadas da Etapa 04 (anti join, full outer join e duas subconsultas), com parametros, o SQL que roda e grafico."""
import altair as alt
import streamlit as st

from src.app import consultas_avancadas as CA
from src.app import exportar, filtros, ui
from src.app.estatistica import formatar_int

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

st.caption("As quatro consultas avançadas da Etapa 04, executadas agora no banco da fonte escolhida. O SQL de cada uma aparece abaixo do "
           "resultado; os parâmetros (janela em dias, categoria de raça/cor) entram como valores ligados, nunca colados no texto.")

aba1, aba2, aba3, aba4 = st.tabs(["1 · Equipes sem atendimento", "2 · Cadastro × atendimentos", "3 · Acima da média", "4 · Acima da proporção"])


def _sql(texto: str) -> None:
    with st.expander("Ver o SQL desta consulta"):
        st.code(texto.strip(), language="sql")


with aba1:
    st.markdown("**Anti join** (`LEFT JOIN ... IS NULL`): equipes ativas **sem nenhum atendimento** na janela escolhida. "
                "O LEFT JOIN mantém as equipes sem correspondência e o `IS NULL` fica só com elas. Serve para achar equipes paradas ou sem registro.")
    dias1 = st.slider("Janela (últimos N dias até hoje)", 30, 365, 90, step=30, key="ca_dias1")
    d1 = CA.sem_atendimento(fonte, dias1)
    sel1 = filtros.cascata(d1, [("Distrito", "distrito_sanitario_codigo"), ("Tipo de equipe", "tipo_equipe")], "ca1")
    with st.container(horizontal=True):
        st.metric("Equipes sem atendimento", formatar_int(len(sel1)), border=True)
        st.metric("Equipes ativas no filtro", formatar_int(len(d1)), border=True, help="Antes dos filtros de distrito e tipo.")
    if sel1.empty:
        st.success("Nenhuma equipe ativa ficou sem atendimento nessa janela.")
    else:
        por_dist = sel1.groupby("distrito_sanitario_codigo", dropna=False).size().reset_index(name="equipes").fillna({"distrito_sanitario_codigo": "sem distrito"})
        st.altair_chart(alt.Chart(por_dist).mark_bar().encode(
            x=alt.X("distrito_sanitario_codigo:N", title="Distrito sanitário"), y=alt.Y("equipes:Q", title="Equipes sem atendimento"),
            tooltip=["distrito_sanitario_codigo", "equipes"]), alt="Equipes sem atendimento por distrito sanitário")
    st.dataframe(sel1.rename(columns={"codigo_equipe": "INE", "nome_equipe": "Equipe", "tipo_equipe": "Tipo", "cnes_unidade": "CNES",
                                      "unidade": "Unidade", "distrito_sanitario_codigo": "Distrito"}),
                 hide_index=True, alt="Equipes ativas sem atendimento na janela")
    exportar.botao_excel("Baixar Excel", sel1, "equipes_sem_atendimento", fonte, chave="ca1_excel")
    _sql(CA.SQL_ANTI_JOIN)

with aba2:
    st.markdown("**Full outer join**: junta os distritos que existem no **cadastro de unidades (CNES)** com os que têm **atendimentos** na janela. "
                "O `FULL OUTER JOIN` mantém os distritos presentes em apenas um dos lados, e a coluna *Origem* diz de qual lado cada um veio. "
                "Serve para achar distrito sem estrutura cadastrada ou sem atendimento.")
    dias2 = st.slider("Janela (últimos N dias até hoje)", 30, 365, 90, step=30, key="ca_dias2")
    d2 = CA.distritos_cadastro_x_atendimento(fonte, dias2)
    sel2 = filtros.cascata(d2, [("Origem", "origem_dos_registros")], "ca2")
    with st.container(horizontal=True):
        st.metric("Distritos", len(sel2), border=True)
        st.metric("Unidades no cadastro", formatar_int(int(sel2["total_unidades"].sum())), border=True)
        st.metric("Atendimentos na janela", formatar_int(int(sel2["atendimentos_na_janela"].sum())), border=True)
    st.altair_chart(alt.Chart(sel2).mark_bar().encode(
        x=alt.X("distrito_sanitario_codigo:N", title="Distrito sanitário"), y=alt.Y("atendimentos_na_janela:Q", title="Atendimentos na janela"),
        color=alt.Color("origem_dos_registros:N", title="Origem"), tooltip=["distrito_sanitario_codigo", "total_unidades", "atendimentos_na_janela",
                                                                          "origem_dos_registros"]),
        alt="Atendimentos na janela por distrito, colorido pela origem do registro")
    st.dataframe(sel2.rename(columns={"distrito_sanitario_codigo": "Distrito", "total_unidades": "Unidades",
                                      "atendimentos_na_janela": "Atendimentos na janela", "origem_dos_registros": "Origem"}),
                 hide_index=True, alt="Distritos do cadastro e dos atendimentos")
    exportar.botao_excel("Baixar Excel", sel2, "cadastro_x_atendimentos", fonte, chave="ca2_excel")
    _sql(CA.SQL_FULL_OUTER_JOIN)

with aba3:
    st.markdown("**Subconsulta escalar (média)**: equipes cujo total de atendimentos é **maior que a média** das equipes com atendimento. "
                "A subconsulta devolve um único valor, a média, e a consulta principal compara cada equipe com ele.")
    d3 = CA.equipes_acima_da_media(fonte)
    if d3.empty:
        st.info("Nenhuma equipe acima da média.")
    else:
        sel3 = filtros.cascata(d3, [("Distrito", "distrito_sanitario_codigo"), ("Unidade", "unidade")], "ca3")
        with st.container(horizontal=True):
            st.metric("Equipes acima da média", formatar_int(len(sel3)), border=True)
            st.metric("Média das equipes", f"{float(d3['media_das_equipes'].iloc[0]):.1f}".replace(".", ","), border=True,
                      help="Média de atendimentos por equipe com atendimento (o valor da subconsulta).")
        topo = sel3.head(15)
        st.altair_chart(alt.Chart(topo).mark_bar().encode(
            y=alt.Y("nome_equipe:N", sort="-x", title=None), x=alt.X("total_atendimentos:Q", title="Atendimentos"),
            tooltip=["nome_equipe", "unidade", "total_atendimentos"]), alt="As 15 equipes com mais atendimentos entre as acima da média")
        st.caption("Gráfico: as 15 maiores. A tabela e o Excel trazem todas as equipes do filtro.")
        st.dataframe(sel3.drop(columns=["media_das_equipes"]).rename(columns={
            "codigo_equipe": "INE", "nome_equipe": "Equipe", "unidade": "Unidade", "distrito_sanitario_codigo": "Distrito",
            "total_atendimentos": "Atendimentos"}), hide_index=True, alt="Equipes com atendimentos acima da média")
        exportar.botao_excel("Baixar Excel", sel3, "equipes_acima_da_media", fonte, chave="ca3_excel")
    _sql(CA.SQL_SUBCONSULTA_MEDIA)

with aba4:
    st.markdown("**Subconsulta escalar (proporção)**: distritos em que a proporção de uma categoria de raça/cor, entre os registros com cor informada, "
                "**supera a proporção do município todo** (calculada pela subconsulta). Por padrão a categoria é pretos e pardos. "
                "É um comparativo interno dos dados do banco, não é o Censo.")
    escolhidas = st.multiselect("Categorias de raça/cor somadas", CA.CATEGORIAS_RACA, default=["Preta", "Parda"], key="ca_cats")
    if not escolhidas:
        st.info("Escolha ao menos uma categoria.")
    else:
        d4 = CA.distritos_acima_da_proporcao(fonte, tuple(escolhidas))
        if d4.empty:
            st.info("Nenhum distrito acima da proporção municipal com essa seleção.")
        else:
            municipal = float(d4["percentual_municipal"].iloc[0])
            with st.container(horizontal=True):
                st.metric("Distritos acima do município", len(d4), border=True)
                st.metric("Proporção municipal", f"{municipal:.1f}".replace(".", ",") + "%", border=True,
                          help="Valor da subconsulta: a proporção entre todos os registros com raça/cor informada.")
            base = alt.Chart(d4).mark_bar().encode(
                x=alt.X("distrito_sanitario_codigo:N", title="Distrito sanitário", sort="-y"),
                y=alt.Y("percentual_distrital:Q", title="% na categoria"),
                tooltip=["distrito_sanitario_codigo", "registros_com_raca_cor", "registros_na_categoria", "percentual_distrital"])
            linha = alt.Chart(d4).mark_rule(color="red", strokeDash=[6, 4]).encode(y=alt.Y("percentual_municipal:Q"))
            st.altair_chart(base + linha, alt="Percentual da categoria por distrito e linha da proporção municipal")
            st.caption("A linha vermelha tracejada é a proporção do município.")
            st.dataframe(d4.rename(columns={"distrito_sanitario_codigo": "Distrito", "registros_com_raca_cor": "Com raça/cor",
                                            "registros_na_categoria": "Na categoria", "percentual_distrital": "% no distrito",
                                            "percentual_municipal": "% no município"}), hide_index=True,
                         alt="Distritos acima da proporção municipal")
            exportar.botao_excel("Baixar Excel", d4, "distritos_acima_da_proporcao", fonte, chave="ca4_excel")
    _sql(CA.SQL_SUBCONSULTA_PROPORCAO)
