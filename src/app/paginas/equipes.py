import altair as alt
import pandas as pd
import streamlit as st

from src.app import dados, exportar, filtros, ui
from src.app.estatistica import N_MINIMO, adicionar_taxa, formatar_int

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

st.caption("Prioriza **equipes** (não pessoas) para apoio e capacitação, pelo menor preenchimento de raça/cor. "
           "Faixas: Baixa (< 50%), Moderada (< 80%), Alta. As faixas são critérios ilustrativos, não metas oficiais.")

ini, fim = ui.filtro_periodo(fonte, "equipes")
ui.exigir_periodo(fonte, ini, fim)
eq = dados.equipes(fonte, ini, fim)      # sem % de ACS: o dado por tipo de profissional nao tem base real no mock (hipotese H10)

base = filtros.cascata(eq, [("Distrito", "distrito"), ("Unidade", "unidade"), ("Equipe", "nome_equipe")], "eqp")
with st.container(horizontal=True, vertical_alignment="bottom"):
    faixas = st.pills("Faixa de raça/cor", ["Baixa", "Moderada", "Alta"], selection_mode="multi", default=["Baixa", "Moderada"], key="eqp_faixas")
    minimo = st.number_input("Mínimo de atendimentos", min_value=1, max_value=500, value=N_MINIMO, step=5, key="eqp_min",
                             help="Filtro, não total: equipes com menos atendimentos que isso no período ficam fora dos cartões e do ranking "
                                  "(taxas com poucos atendimentos são instáveis).")

visivel = base[base["total_atendimentos"] >= minimo]       # respeita distrito, unidade, equipe e o mínimo
if visivel.empty:
    st.info(f"Nenhuma equipe tem {minimo} atendimentos ou mais com estes filtros. Diminua o **mínimo de atendimentos** ou amplie o período "
            "na barra lateral (em períodos curtos, cada equipe tem poucos atendimentos).",
            icon=":material/filter_alt_off:", title="Sem equipes para mostrar")
    st.stop()
sel = visivel[visivel["faixa_raca_cor"].isin(faixas)] if faixas else visivel
sel = sel.sort_values(["completude_raca_cor_pct", "codigo_equipe"]).reset_index(drop=True)

contagem = visivel["faixa_raca_cor"].value_counts().reindex(["Baixa", "Moderada", "Alta"], fill_value=0)
with st.container(horizontal=True):
    for faixa in contagem.index:
        st.metric(f"Equipes na faixa {faixa.lower()}", formatar_int(contagem[faixa]), border=True,
                  help="Quantidade de equipes (não de atendimentos) nesta faixa, entre as que passaram no mínimo de atendimentos. "
                       "Não depende do botão de faixa.")
    st.metric("Equipes mostradas no ranking", formatar_int(len(sel)), border=True,
              help="Equipes das faixas marcadas no botão acima. É o número de linhas da tabela abaixo.")

st.subheader("Ranking")
colunas = {"codigo_equipe": "INE", "nome_equipe": "Equipe", "unidade": "Unidade", "distrito": "Distrito",
           "total_atendimentos": "Atendimentos", "completude_raca_cor_pct": "Raça/cor",
           "completude_deficiencia_pct": "Deficiência", "taxa_pergunta_orientacao_10_mais_pct": "Orientação (10+)",
           "taxa_pergunta_identidade_genero_10_mais_pct": "Gênero (10+)", "faixa_raca_cor": "Faixa"}
barra = lambda t: st.column_config.ProgressColumn(t, min_value=0, max_value=100, format="%.0f%%")
evento = st.dataframe(
    sel[list(colunas)].rename(columns=colunas), hide_index=True, on_select="rerun", selection_mode="single-row", key="eqp_tabela",
    column_config={"Raça/cor": barra("Raça/cor"), "Deficiência": barra("Deficiência"), "Orientação (10+)": barra("Orientação (10+)"),
                   "Gênero (10+)": barra("Gênero (10+)")},
    alt="Ranking das equipes de saúde da família pela taxa de preenchimento de raça/cor, deficiência, orientação e gênero")
st.caption(":material/info: **O que mostra:** cada linha é uma equipe, ordenada da menor para a maior taxa de raça/cor; as barras são a parcela dos atendimentos "
           "em que o campo foi perguntado (Sim ou Não). **Como ler:** barra cheia = campo perguntado quase sempre; barra curta = candidata a apoio. "
           "Clique em uma linha para ver a evolução da equipe.")
exportar.botao_excel("Baixar Excel (ranking filtrado)", sel[list(colunas)].rename(columns=colunas), "equipes", fonte, chave="eqp_excel")

linhas = evento.selection.rows if evento and evento.selection else []
if linhas:
    e = sel.iloc[linhas[0]]
    st.subheader(f"Evolução: {e['nome_equipe']} ({e['codigo_equipe']})")
    mensal = dados.equipe_mensal(fonte, e["codigo_equipe"], ini, fim)
    campos = [("Raça/cor", "perguntou_raca", "atendimentos"), ("Orientação (10+)", "perguntou_orientacao", "atendimentos_10_mais"),
              ("Gênero (10+)", "perguntou_genero", "atendimentos_10_mais")]
    series = [adicionar_taxa(mensal.assign(k=mensal[k], n=mensal[n]), "k", "n").assign(campo=r)[["mes", "campo", "taxa_pct", "n", "taxa_ok"]]
              for r, k, n in campos]
    longo = pd.concat(series)
    with st.container(border=True):
        st.altair_chart(
            alt.Chart(longo).mark_line(point=True).encode(
                x=alt.X("mes:N", title="Mês"), y=alt.Y("taxa_pct:Q", title="Taxa de pergunta (%)", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color("campo:N", title="Campo"), tooltip=["mes", "campo", alt.Tooltip("taxa_pct:Q", format=".1f"), "n"]),
            alt=f"Evolução mensal da taxa de pergunta da equipe {e['nome_equipe']}")
        ui.legenda("a taxa de pergunta mensal da equipe escolhida, uma linha por campo.",
                   "linha subindo = a equipe está perguntando mais; caindo = menos. Compare com o restante do ranking acima.",
                   "por equipe e mês o n é pequeno (cerca de 8 a 25 atendimentos): leia a tendência, não cada ponto.")
    # alerta de salto atipico: alta repentina merece checagem, nao elogio
    ori = longo[longo["campo"] == "Orientação (10+)"].set_index("mes")["taxa_pct"].dropna()
    if len(ori) >= 6 and ori.iloc[-3:].mean() - ori.iloc[:-3].mean() > 40:
        st.warning("A taxa de pergunta de orientação subiu mais de 40 pontos nos últimos 3 meses. Alta repentina merece "
                   "**checagem** (mudança de rotina? erro de registro?) antes de ser tratada como mudança real.",
                   icon=":material/warning:", title="Salto atípico")
