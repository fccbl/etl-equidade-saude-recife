import altair as alt
import pandas as pd
import streamlit as st

from src.app import dados, exportar, filtros, ui
from src.app.estatistica import adicionar_taxa, comparar_profissionais, formatar_int, formatar_pct, proporcao_por_grupo
from src.app.mapas import mapa_distritos

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)
st.caption(ui.DEFINICOES)
ini, fim = ui.filtro_periodo(fonte, "equidade")        # vale para todos os blocos desta pagina
r = ui.exigir_periodo(fonte, ini, fim)                  # resumo do periodo (para a pagina se estiver vazio)

# ---------------------------------------------------------------- KPIs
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
prof = dados.por_profissional(fonte, ini, fim)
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
dist = dados.por_distrito(fonte, ini, fim)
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
rc_total = proporcao_por_grupo(dados.raca_por_distrito(fonte, ini, fim), "distrito", "raca_cor", "registros")   # % calculado antes de filtrar a raca
rc = filtros.cascata(rc_total, [("Distrito", "distrito"), ("Raça/cor", "raca_cor")], "eq_rc")
# Coluna "Censo 2022": a mesma divisao na populacao do Recife, para comparar o que as equipes registram com a referencia.
_censo = censo[censo["raca_cor"].isin(rc_total["raca_cor"].unique())].rename(columns={"populacao": "registros"})
_censo = proporcao_por_grupo(_censo.assign(distrito="Censo 2022"), "distrito", "raca_cor", "registros")
_censo = _censo[_censo["raca_cor"].isin(rc["raca_cor"].unique())]
rc_grafico = pd.concat([_censo[["distrito", "raca_cor", "registros", "pct"]], rc[["distrito", "raca_cor", "registros", "pct"]]], ignore_index=True)
_ordem_x = ["Censo 2022"] + sorted(rc["distrito"].unique())
with st.container(border=True):
    st.altair_chart(
        alt.Chart(rc_grafico).mark_bar().encode(
            x=alt.X("distrito:N", title="Distrito sanitário", sort=_ordem_x, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("raca_cor:N"),
            y=alt.Y("pct:Q", title="% dos registros", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color("raca_cor:N", title="Raça/cor"),
            opacity=alt.condition(alt.datum.distrito == "Censo 2022", alt.value(0.45), alt.value(1)),     # a referencia fica mais clara
            tooltip=["distrito", "raca_cor", alt.Tooltip("pct:Q", format=".1f", title="% dos registros"), alt.Tooltip("registros:Q", format=",.0f")]),
        alt="Percentual de cada raça/cor registrada em cada distrito sanitário, em colunas lado a lado, com a população do Censo 2022 ao lado")
    ui.legenda("como se dividem os registros de raça/cor dentro de cada distrito: cada grupo de colunas é um distrito (soma 100%) e cada cor é uma raça/cor, "
               "com a altura proporcional à sua parcela. O primeiro grupo, **Censo 2022** (mais claro), é a população do Recife, para comparação.",
               "compare a altura de cada cor entre distritos e contra o Censo. Uma coluna muito diferente da referência (por exemplo, muitos registros \"Amarela\") pede checagem do cadastro.",
               "quem busca a Atenção Básica não é igual à população residente, e os dados atuais são sintéticos: é um alerta de inconsistência, não uma conclusão sobre o distrito.")

# ---------------------------------------------------------------- evolucao
st.subheader("Evolução mensal")
_ordem = ["ACS", "Enfermeiro", "Médico"]
_profs = dados.por_profissional(fonte, ini, fim)["profissional"].dropna().tolist()      # so os tipos que existem na fonte
_profs = sorted(_profs, key=lambda p: (_ordem.index(p) if p in _ordem else len(_ordem), p))
MODOS = ["Todos os campos", "Comparar profissionais"]
if len(_profs) < 2:
    MODOS = MODOS[:1]                         # nao ha o que comparar com um tipo so
if st.session_state.get("eq_modo") not in MODOS:
    st.session_state.pop("eq_modo", None)
modo = st.segmented_control("Ver", MODOS, default=MODOS[0], required=True, key="eq_modo",
                            help="Todos os campos: as 4 linhas de um profissional. Comparar profissionais: 1 campo, uma linha por profissional.")
if modo == "Comparar profissionais":
    campo_cmp = st.segmented_control("Campo a comparar", [c[0] for c in campos], default=campos[0][0], required=True, key="eq_campo_cmp")
    k_, n_ = next((k_, n_) for rotulo, k_, n_ in campos if rotulo == campo_cmp)
    evs = {p: dados.evolucao_mensal(fonte, p, ini, fim) for p in _profs}
    todos_meses = sorted({m for e in evs.values() for m in e["mes"]})
else:
    if st.session_state.get("eq_prof") not in ["Todos"] + _profs:
        st.session_state.pop("eq_prof", None)
    prof_sel = st.segmented_control("Profissional", ["Todos"] + _profs, default="Todos", required=True, key="eq_prof")
    ev = dados.evolucao_mensal(fonte, None if prof_sel == "Todos" else prof_sel, ini, fim)
    todos_meses = ev["mes"].tolist()
inicio, fim_mes = todos_meses[0], todos_meses[-1]       # o periodo vem do filtro global (barra lateral)
st.caption(":material/event: Meses do período escolhido no topo da página. "
           "Se a data inicial ou final cair no meio de um mês, esse mês aparece só com os dias escolhidos.")

if modo == "Comparar profissionais":
    serie_cmp, resumo_cmp = comparar_profissionais(evs, k_, n_, inicio, fim_mes)
    with st.container(border=True):
        validos = serie_cmp[serie_cmp["taxa_ok"]] if not serie_cmp.empty else serie_cmp
        if validos.empty:
            st.info("Sem meses com atendimentos suficientes (n ≥ 30) no período.", icon=":material/info:")
        else:
            st.altair_chart(
                alt.Chart(validos).mark_line(point=True).encode(
                    x=alt.X("mes:N", title="Mês"), y=alt.Y("taxa_pct:Q", title=f"Taxa de pergunta: {campo_cmp} (%)", scale=alt.Scale(domain=[0, 100])),
                    color=alt.Color("profissional:N", title="Profissional", sort=_profs),
                    tooltip=["mes", "profissional", alt.Tooltip("taxa_pct:Q", format=".1f"), "n"]),
                alt=f"Evolução mensal da taxa de pergunta de {campo_cmp.lower()} por tipo de profissional")
        ui.legenda(f"a taxa de pergunta de **{campo_cmp.lower()}** mês a mês, com uma linha para cada tipo de profissional.",
                   "linhas mais altas = esse profissional pergunta mais. A tabela abaixo resume o período inteiro, com o intervalo de confiança de 95%.",
                   "o objetivo é ver onde o cadastro falha para apoiar a capacitação, não avaliar pessoas. Meses com n < 30 ficam de fora.")
        if not resumo_cmp.empty:
            resumo_cmp["IC 95%"] = [f"{formatar_pct(a)} a {formatar_pct(b)}" for a, b in zip(resumo_cmp["taxa_ic_baixo"], resumo_cmp["taxa_ic_alto"])]
            resumo_cmp["taxa_pct"] = resumo_cmp["taxa_pct"].where(resumo_cmp["taxa_ok"])
            st.dataframe(resumo_cmp[["profissional", "taxa_pct", "IC 95%", "n"]].rename(columns={
                "profissional": "Profissional", "taxa_pct": "Taxa no período", "n": "n (atendimentos)"}), hide_index=True,
                column_config={"Taxa no período": st.column_config.NumberColumn(format="%.1f%%"), "n (atendimentos)": st.column_config.NumberColumn(format="%d")},
                alt=f"Taxa de pergunta de {campo_cmp.lower()} por profissional no período, com intervalo de confiança")
    ev_long_excel = serie_cmp.assign(campo=campo_cmp)[["mes", "profissional", "campo", "taxa_pct", "n"]].rename(columns={
        "mes": "Mês", "profissional": "Profissional", "campo": "Campo", "taxa_pct": "Taxa (%)"}) if not serie_cmp.empty else pd.DataFrame()
else:
    ev = ev[(ev["mes"] >= inicio) & (ev["mes"] <= fim_mes)]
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
                   "cada linha é um campo. Linha subindo = o campo está sendo perguntado em mais atendimentos; caindo = menos. "
                   "Para comparar ACS, enfermeiro e médico, troque \"Ver\" para *Comparar profissionais*.",
                   "meses com poucos atendimentos (n < 30) ficam de fora; oscilações pequenas podem ser acaso.")
    ev_long_excel = ev_long.drop(columns=["taxa_ok"]).rename(columns={"mes": "Mês", "campo": "Campo", "taxa_pct": "Taxa (%)"})

with st.expander("Distribuição das categorias informadas"):
    st.caption("Contagens pequenas: use com cautela. Categorias raras variam muito de uma amostra para outra (aula 9).")
    for coluna, titulo in (("identidade_genero", "Identidade de gênero"), ("orientacao_sexual", "Orientação sexual")):
        d = dados.distribuicao_categoria(fonte, coluna, ini, fim)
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
     "Raça-cor por distrito": rc.rename(columns={"distrito": "Distrito", "raca_cor": "Raça/cor", "registros": "Registros", "pct": "% no distrito"}),
     "Evolução mensal": ev_long_excel},
    "equidade", fonte, chave="eq_excel")
