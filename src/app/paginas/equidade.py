import altair as alt
import pandas as pd
import streamlit as st

from src.app import dados, exportar, filtros, ui
from src.app.estatistica import adicionar_taxa, formatar_int, formatar_pct
from src.app.mapas import mapa_distritos

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)
st.caption(ui.DEFINICOES)

# ---------------------------------------------------------------- KPIs
r = dados.resumo(fonte)
campos = [("Raça/cor", "perguntou_raca", "atendimentos"), ("Deficiência", "perguntou_deficiencia", "atendimentos"),
          ("Orientação sexual (10+)", "perguntou_orientacao", "atendimentos_10_mais"),
          ("Identidade de gênero (10+)", "perguntou_genero", "atendimentos_10_mais")]
st.subheader("Taxa de pergunta")
with st.container(horizontal=True):
    for rotulo, k, n in campos:
        t = adicionar_taxa(pd.DataFrame({"k": [r[k]], "n": [r[n]]}), "k", "n").iloc[0]
        ui.cabecalho_kpi(rotulo, t["taxa_pct"], r[k], r[n], bool(t["taxa_ok"]))
with st.container(horizontal=True):
    for rotulo, k, n in (("Recusaram informar orientação", "recusou_orientacao", "perguntou_orientacao"),
                         ("Recusaram informar identidade de gênero", "recusou_genero", "perguntou_genero")):
        t = adicionar_taxa(pd.DataFrame({"k": [r[k]], "n": [r[n]]}), "k", "n").iloc[0]
        ui.cabecalho_kpi(rotulo + " (entre perguntados)", t["taxa_pct"], r[k], r[n], bool(t["taxa_ok"]))
st.caption(f"{formatar_int(r['atendimentos'])} atendimentos; {formatar_int(r['atendimentos_10_mais'])} de pessoas com 10 anos ou mais.")

# ---------------------------------------------------------------- por profissional
st.subheader("Quem pergunta: por tipo de profissional")
prof = dados.por_profissional(fonte)
linhas = []
for rotulo, k, n in campos:
    t = adicionar_taxa(prof.assign(k=prof[k], n=prof[n]), "k", "n")
    linhas.append(t.assign(campo=rotulo)[["profissional", "campo", "taxa_pct", "taxa_ic_baixo", "taxa_ic_alto", "n", "taxa_ok"]])
CURTO = {"Orientação sexual (10+)": "Orientação (10+)", "Identidade de gênero (10+)": "Gênero (10+)"}      # rótulos dos gráficos
prof_long = pd.concat(linhas)
prof_long["campo"] = prof_long["campo"].replace(CURTO)
base = alt.Chart(prof_long[prof_long["taxa_ok"]]).encode(
    x=alt.X("campo:N", title=None, sort=[CURTO.get(c[0], c[0]) for c in campos], axis=alt.Axis(labelAngle=0, labelLimit=170)),
    xOffset="profissional:N",
    color=alt.Color("profissional:N", title="Profissional"))
barras = base.mark_bar().encode(y=alt.Y("taxa_pct:Q", title="Taxa de pergunta (%)", scale=alt.Scale(domain=[0, 100])),
                                tooltip=["profissional", "campo", alt.Tooltip("taxa_pct:Q", format=".1f"), "n"])
erro = base.mark_errorbar().encode(y=alt.Y("taxa_ic_baixo:Q", title=""), y2="taxa_ic_alto:Q")
with st.container(border=True):
    st.altair_chart(barras + erro, alt="Taxa de pergunta de cada campo por tipo de profissional, com intervalo de confiança")
    ui.legenda("em que parcela dos atendimentos cada tipo de profissional (ACS, enfermeiro, médico) perguntou cada campo. "
               "Cada grupo de barras é um campo; cada cor é um profissional; o traço fino é o intervalo de confiança de 95%.",
               "barra mais alta = pergunta mais. Se os traços de duas barras não se sobrepõem, a diferença provavelmente não é acaso.",
               "o objetivo é entender onde o cadastro falha para apoiar a capacitação, não avaliar pessoas.")

# ---------------------------------------------------------------- por distrito (taxas, nao contagens)
st.subheader("Por distrito sanitário")
dist = dados.por_distrito(fonte)
censo = dados.censo_raca(fonte)
negra_censo = 100 * censo.loc[censo["raca_cor"].isin(["Preta", "Parda"]), "populacao"].sum() / censo["populacao"].sum()
indicadores = {
    "Taxa de pergunta: orientação sexual (10+)": ("perguntou_orientacao", "atendimentos_10_mais", None),
    "Taxa de pergunta: identidade de gênero (10+)": ("perguntou_genero", "atendimentos_10_mais", None),
    "Taxa de pergunta: raça/cor": ("perguntou_raca", "atendimentos", None),
    "Pessoas com deficiência (% entre perguntados, 2+)": ("com_deficiencia", "deficiencia_base",
                                                          "Censo 2022, município: 8,4% de pessoas com deficiência."),
    "Pretos e pardos (% entre os com raça/cor)": ("pretos_pardos", "perguntou_raca",
                                                  f"Censo 2022, município: {negra_censo:.1f}%".replace(".", ",") + " (referência municipal, não por distrito)."),
}
# So os indicadores que a fonte consegue calcular (denominador > 0); o PEC pode nao ter, por exemplo, orientacao ou genero.
indicadores = {nome: v for nome, v in indicadores.items() if dist[v[1]].sum() > 0}
if st.session_state.get("eq_indicador") not in indicadores:
    st.session_state.pop("eq_indicador", None)      # a escolha vinha de outra fonte e nao existe aqui
escolha = st.segmented_control("Indicador", list(indicadores), default=list(indicadores)[0], required=True,
                               key="eq_indicador", width="stretch")
k, n, referencia = indicadores[escolha]
dist_t = adicionar_taxa(dist.assign(k=dist[k], n=dist[n]), "k", "n").rename(columns={"taxa_ok": "ok"})
sel_dist = filtros.cascata(dist_t, [("Distrito", "distrito")], "eq_dist")
escolhidos = sel_dist["distrito"].tolist() if len(sel_dist) < len(dist_t) else None
col_mapa, col_tab = st.columns([1, 1.2])
with col_mapa, st.container(border=True):
    st.pydeck_chart(mapa_distritos(dist_t, "taxa_pct", escolha, selecionados=escolhidos), height=380,
                    alt=f"Mapa dos distritos sanitários do Recife: {escolha}")
    ui.legenda(f"o indicador escolhido acima ({escolha.lower()}), pintado em cada distrito sanitário.",
               "quanto mais escuro, maior a taxa. Cinza = poucos registros (n < 30), sem taxa confiável."
               + (f" Referência: {referencia}" if referencia else ""))
with col_tab, st.container(border=True):
    tabela = sel_dist[["distrito", "taxa_pct", "taxa_ic_baixo", "taxa_ic_alto", "n", "ok"]].copy()
    tabela["IC 95%"] = [f"{formatar_pct(a)} a {formatar_pct(b)}" for a, b in zip(tabela["taxa_ic_baixo"], tabela["taxa_ic_alto"])]
    tabela["taxa_pct"] = tabela["taxa_pct"].where(tabela["ok"])
    st.dataframe(
        tabela[["distrito", "taxa_pct", "IC 95%", "n"]].rename(columns={"distrito": "Distrito", "taxa_pct": "Taxa", "n": "n"}),
        hide_index=True, column_config={"Taxa": st.column_config.NumberColumn(format="%.1f%%"),
                                        "n": st.column_config.NumberColumn("n (denominador)", format="%d")},
        alt=f"Taxa por distrito para o indicador {escolha}, com intervalo de confiança e denominador")
    ui.legenda("a taxa de cada distrito, o intervalo de confiança de 95% (faixa provável do valor verdadeiro) e o n, o total de atendimentos que a taxa considera.",
               "compare distritos pela taxa. Intervalos que se sobrepõem indicam diferença que pode ser só acaso.",
               "nunca compare pela contagem: distritos com mais equipes teriam mais registros só por tamanho.")

# ---------------------------------------------------------------- raca/cor por distrito (inconsistencias)
st.subheader("Raça/cor registrada em cada distrito")
rc_total = dados.raca_por_distrito(fonte)
rc = filtros.cascata(rc_total, [("Distrito", "distrito"), ("Raça/cor", "raca_cor")], "eq_rc")
with st.container(border=True):
    st.altair_chart(
        alt.Chart(rc).mark_bar().encode(
            x=alt.X("distrito:N", title="Distrito sanitário"), y=alt.Y("registros:Q", stack="normalize", title="% dos registros", axis=alt.Axis(format="%")),
            color=alt.Color("raca_cor:N", title="Raça/cor"), tooltip=["distrito", "raca_cor", "registros"]),
        alt="Distribuição de raça/cor registrada em cada distrito sanitário")
    ui.legenda("como se dividem os registros de raça/cor dentro de cada distrito (cada coluna soma 100%, cada cor é uma categoria).",
               "compare o tamanho de cada faixa colorida entre distritos. Uma faixa destoante (por exemplo, muitos registros \"Amarela\") pede checagem do cadastro.",
               "é um alerta de inconsistência, não uma conclusão sobre a população do distrito.")

# ---------------------------------------------------------------- evolucao
st.subheader("Evolução mensal")
_ordem = ["ACS", "Enfermeiro", "Médico"]
_profs = dados.por_profissional(fonte)["profissional"].dropna().tolist()      # so os tipos que existem na fonte
_profs = sorted(_profs, key=lambda p: (_ordem.index(p) if p in _ordem else len(_ordem), p))
if st.session_state.get("eq_prof") not in ["Todos"] + _profs:
    st.session_state.pop("eq_prof", None)
prof_sel = st.segmented_control("Profissional", ["Todos"] + _profs, default="Todos", required=True, key="eq_prof")
ev = dados.evolucao_mensal(fonte, None if prof_sel == "Todos" else prof_sel)
meses = ev["mes"].tolist()
if len(meses) > 1:
    inicio, fim = st.select_slider("Período (mês inicial e final)", options=meses, value=(meses[0], meses[-1]), key="eq_periodo")
    ev = ev[(ev["mes"] >= inicio) & (ev["mes"] <= fim)]
series = []
for rotulo, k_, n_ in campos:
    t = adicionar_taxa(ev.assign(k=ev[k_], n=ev[n_]), "k", "n")
    series.append(t.assign(campo=rotulo)[["mes", "campo", "taxa_pct", "n", "taxa_ok"]])
ev_long = pd.concat(series)
ev_long["campo"] = ev_long["campo"].replace(CURTO)
with st.container(border=True):
    st.altair_chart(
        alt.Chart(ev_long[ev_long["taxa_ok"]]).mark_line(point=True).encode(
            x=alt.X("mes:N", title="Mês"), y=alt.Y("taxa_pct:Q", title="Taxa de pergunta (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color("campo:N", title="Campo"), tooltip=["mes", "campo", alt.Tooltip("taxa_pct:Q", format=".1f"), "n"]),
        alt=f"Evolução mensal da taxa de pergunta de cada campo ({prof_sel.lower()})")
    ui.legenda("como a taxa de pergunta de cada campo muda de mês para mês, para o profissional escolhido (use o filtro acima).",
               "cada linha é um campo. Linha subindo = o campo está sendo perguntado em mais atendimentos; caindo = menos.",
               "meses com poucos atendimentos (n < 30) ficam de fora; oscilações pequenas podem ser acaso.")

with st.expander("Distribuição das categorias informadas"):
    st.caption("Contagens pequenas: use com cautela. Categorias raras variam muito de uma amostra para outra (aula 9).")
    for coluna, titulo in (("identidade_genero", "Identidade de gênero"), ("orientacao_sexual", "Orientação sexual")):
        d = dados.distribuicao_categoria(fonte, coluna)
        st.markdown(f"**{titulo}** · {formatar_int(d['registros'].sum())} registros")
        st.dataframe(d.assign(pct=100 * d["registros"] / d["registros"].sum()), hide_index=True,
                     column_config={"pct": st.column_config.NumberColumn("%", format="%.2f")}, alt=f"Distribuição de {titulo.lower()}")

# ---------------------------------------------------------------- exportar
st.subheader("Exportar")
kpis = pd.DataFrame([{"Campo": rotulo, "Perguntados": r[k], "Base": r[n]} for rotulo, k, n in campos])
exportar.botao_excel(
    "Baixar Excel (todas as tabelas desta página)",
    {"Taxa de pergunta": kpis,
     "Por profissional": prof_long.drop(columns=["taxa_ok"]).rename(columns={"profissional": "Profissional", "campo": "Campo",
         "taxa_pct": "Taxa (%)", "taxa_ic_baixo": "IC95% baixo", "taxa_ic_alto": "IC95% alto"}),
     "Por distrito": tabela[["distrito", "taxa_pct", "IC 95%", "n"]].rename(columns={"distrito": "Distrito", "taxa_pct": "Taxa (%)"}),
     "Raça-cor por distrito": rc,
     "Evolução mensal": ev_long.drop(columns=["taxa_ok"]).rename(columns={"mes": "Mês", "campo": "Campo", "taxa_pct": "Taxa (%)"})},
    "equidade", fonte, chave="eq_excel")
