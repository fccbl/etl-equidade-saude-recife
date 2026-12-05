"""Estatistica descritiva das equipes: medidas de posicao e dispersao, distribuicoes, correlacoes e tendencia."""
import altair as alt
import pandas as pd
import streamlit as st

from src.app import dados, descritiva as d, exportar, filtros, ui
from src.app.estatistica import N_MINIMO, formatar_dec, formatar_int, opcoes_sem, outliers_iqr

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

st.caption("Cada ponto das análises é uma **equipe de Saúde da Família** no período escolhido acima (soma dos meses). "
           "Todas as medidas são calculadas na hora a partir das consultas ao banco (view `v_atendimentos`).")

ini, fim = ui.filtro_periodo(fonte, "estatistica")
ui.exigir_periodo(fonte, ini, fim)
base_mes = dados.equipe_mes(fonte, ini, fim)
if base_mes.empty:
    st.info("Não há atendimentos de equipes ESF nesta fonte.", icon=":material/info:")
    st.stop()
meses = sorted(base_mes["mes"].unique())

# ---------------------------------------------------------------- filtros
with st.container(horizontal=True, vertical_alignment="bottom"):
    chave = st.selectbox("Indicador", list(d.INDICADORES), format_func=lambda k: d.INDICADORES[k][0], key="est_indicador",
                         help="Taxa de pergunta: o campo foi perguntado (Sim ou Não). Orientação e gênero contam só 10 anos ou mais.")
    inicio, fim_mes = meses[0], meses[-1]       # o periodo vem do filtro da pagina: aqui so os meses que ele traz
    minimo = st.number_input("Mínimo de atendimentos por equipe", min_value=1, max_value=2000, value=N_MINIMO, step=10, key="est_min",
                             help="Equipes com poucos atendimentos têm taxas instáveis e distorcem a variância.")

rotulo, _, denominador = d.INDICADORES[chave]
col = f"{chave}_pct"
todas = d.por_equipe(base_mes, inicio, fim_mes)
eq = filtros.cascata(todas, [("Distrito", "distrito")], "est")
eq = eq[eq[denominador] >= minimo].reset_index(drop=True)
distritos = sorted(eq["distrito"].unique())
mes_filtrado = base_mes[base_mes["codigo_equipe"].isin(eq["codigo_equipe"])]

if eq.empty:
    st.warning("Nenhuma equipe atende aos filtros. Diminua o mínimo de atendimentos ou amplie o período.", icon=":material/filter_alt_off:")
    st.stop()

m = d.medidas(eq[col])
pct = lambda v: "—" if v is None or pd.isna(v) else formatar_dec(v) + "%"
_p = lambda v: "< 0,001" if v < 0.001 else "= " + formatar_dec(v, 3)

# ---------------------------------------------------------------- indicadores resumidos
with st.container(horizontal=True):
    st.metric("Equipes", formatar_int(m["n"]), border=True, help=f"Equipes ESF com ao menos {minimo} atendimentos no denominador.")
    st.metric("Atendimentos", formatar_int(eq["atendimentos"].sum()), border=True,
              help=f"Média de {formatar_dec(eq['atendimentos'].mean())} por equipe no período.")
    st.metric("Média", pct(m["media"]), border=True, help=f"Média da taxa de {rotulo.lower()} entre as equipes.")
    st.metric("Mediana", pct(m["mediana"]), border=True, help="Metade das equipes está abaixo deste valor. Menos sensível a extremos que a média.")
    cm = m["classe_modal"]
    st.metric("Moda (classe modal)", f"{cm[0]:.0f}–{cm[1]:.0f}%" if cm else "—", border=True,
              help=f"Faixa de {d.LARGURA_CLASSE} pontos com mais equipes. Para uma taxa (variável contínua), a moda é a da classe.")
    st.metric("Desvio padrão", formatar_dec(m["desvio_padrao"]) + " p.p.", border=True,
              help=f"Variância amostral: {formatar_dec(m['variancia'])} p.p.². Coeficiente de variação: {pct(m['cv_pct'])}.")

# ---------------------------------------------------------------- 1 e 2: distribuicao
c1, c2 = st.columns(2)
with c1, st.container(border=True):
    st.markdown(f"**1. Distribuição das equipes** · {rotulo}")
    hist = alt.Chart(eq).mark_bar(opacity=0.85).encode(
        x=alt.X(f"{col}:Q", bin=alt.Bin(step=d.LARGURA_CLASSE), title="Taxa de pergunta (%)"),
        y=alt.Y("count():Q", title="Equipes"), tooltip=[alt.Tooltip("count():Q", title="Equipes")])
    linhas = pd.DataFrame({"medida": ["Média", "Mediana"], "valor": [m["media"], m["mediana"]]})
    regras = alt.Chart(linhas).mark_rule(strokeWidth=2, strokeDash=[6, 3]).encode(
        x="valor:Q", color=alt.Color("medida:N", title=None, scale=alt.Scale(domain=["Média", "Mediana"], range=["#d62728", "#2ca02c"])),
        tooltip=["medida", alt.Tooltip("valor:Q", format=".1f")])
    st.altair_chart(hist + regras, alt=f"Histograma da taxa de pergunta de {rotulo} por equipe, com média e mediana")
    ui.legenda(f"quantas equipes têm cada nível de taxa de {rotulo} (cada barra é uma classe de taxa; a altura é o número de equipes). "
               "As linhas tracejadas marcam a média (vermelha) e a mediana (verde).",
               "o pico mostra onde a maioria das equipes está; média bem diferente da mediana indica equipes extremas puxando o resultado.")
    assim = m["assimetria"]
    if not pd.isna(assim):
        lado = "à esquerda (cauda de equipes com taxa baixa)" if assim < -0.5 else "à direita (cauda de equipes com taxa alta)" if assim > 0.5 else "aproximadamente simétrica"
        st.caption(f"Assimetria {formatar_dec(assim, 2)}: distribuição {lado}.")

with c2, st.container(border=True):
    st.markdown("**2. Dispersão por distrito** (boxplot)")
    atipicas = outliers_iqr(eq, "distrito", col)
    caixa = alt.Chart(eq).mark_boxplot(extent=1.5, size=28, outliers=False).encode(
        x=alt.X("distrito:N", title="Distrito"), y=alt.Y(f"{col}:Q", title="Taxa de pergunta (%)", scale=alt.Scale(zero=False)),
        color=alt.Color("distrito:N", legend=None))
    # Os pontos fora das hastes sao desenhados por nós (e nao pelo boxplot), para ter o nome da equipe ao passar o mouse.
    pontos_fora = alt.Chart(atipicas).mark_point(filled=False, size=70, strokeWidth=2).encode(
        x="distrito:N", y=f"{col}:Q", color=alt.Color("distrito:N", legend=None),
        tooltip=["nome_equipe", "distrito", alt.Tooltip(f"{col}:Q", title="Taxa (%)", format=".1f"), alt.Tooltip("atendimentos:Q", title="Atendimentos")])
    st.altair_chart(caixa + pontos_fora, alt=f"Boxplot da taxa de {rotulo} por distrito, com as equipes atípicas como círculos")
    ui.legenda("a variação da taxa entre as equipes de cada distrito (um boxplot por distrito).",
               "a caixa cobre a metade central das equipes (do 1º ao 3º quartil) e o traço dentro dela é a mediana. Caixa baixa = distrito com taxas menores; "
               "caixa alta e larga = equipes muito diferentes entre si. As hastes (linhas finas) vão até as equipes mais extremas que ainda são normais.",
               "cada **círculo vazado** é uma **equipe atípica (outlier)**: sua taxa está muito acima ou muito abaixo das demais do distrito "
               "(a mais de 1,5 vez a altura da caixa, contada a partir dela). Não é erro: é uma equipe para checar. Passe o mouse no círculo para ver qual é.")
    if len(atipicas):
        with st.expander(f"Ver as {len(atipicas)} equipes atípicas"):
            st.dataframe(atipicas[["nome_equipe", "distrito", col, "atendimentos"]].sort_values(col).rename(columns={
                "nome_equipe": "Equipe", "distrito": "Distrito", col: "Taxa (%)", "atendimentos": "Atendimentos"}), hide_index=True,
                column_config={"Taxa (%)": st.column_config.NumberColumn(format="%.1f")}, alt="Equipes atípicas (outliers) por distrito")

# ---------------------------------------------------------------- 3 e 4: comparativos
c3, c4 = st.columns(2)
with c3, st.container(border=True):
    st.markdown("**3. Média ± desvio padrão por distrito**")
    barras = alt.Chart(eq).mark_bar(opacity=0.8).encode(
        x=alt.X("distrito:N", title="Distrito"), y=alt.Y(f"mean({col}):Q", title="Média da taxa (%)"),
        color=alt.Color("distrito:N", legend=None),
        tooltip=["distrito", alt.Tooltip(f"mean({col}):Q", title="Média", format=".1f"),
                 alt.Tooltip(f"median({col}):Q", title="Mediana", format=".1f"),
                 alt.Tooltip(f"stdev({col}):Q", title="Desvio padrão", format=".1f"), alt.Tooltip("count():Q", title="Equipes")])
    erro = alt.Chart(eq).mark_errorbar(extent="stdev", color="black").encode(x="distrito:N", y=alt.Y(f"{col}:Q", title=""))
    st.altair_chart(barras + erro, alt=f"Média e desvio padrão da taxa de {rotulo} por distrito")
    ui.legenda("a taxa média das equipes de cada distrito; o traço preto vai de −1 a +1 desvio padrão.",
               "compare a altura das barras entre distritos; traço longo = equipes do distrito são heterogêneas.",
               "médias parecidas com traços longos não indicam diferença real entre distritos.")

with c4, st.container(border=True):
    st.markdown("**4. Equipes por faixa de preenchimento**")
    FAIXAS = ["Baixa (< 50%)", "Moderada (50–80%)", "Alta (≥ 80%)"]
    faixa = pd.cut(eq[col], [-0.1, 49.999, 79.999, 100.1], labels=FAIXAS)
    freq = faixa.value_counts().reindex(faixa.cat.categories, fill_value=0).rename_axis("faixa").reset_index(name="equipes")
    freq["percentual"] = 100 * freq["equipes"] / freq["equipes"].sum()
    escolhida = st.session_state.get("est_faixa")
    if escolhida in FAIXAS:                                  # modo tabela: as equipes da fatia clicada
        da_faixa = eq[faixa == escolhida].sort_values(col)
        st.markdown(f"**{escolhida}**: {formatar_int(len(da_faixa))} equipes")
        tabela_faixa = da_faixa[["nome_equipe", col, "distrito", "atendimentos"]].rename(columns={
            "nome_equipe": "Equipe", "distrito": "Distrito", col: "Taxa (%)", "atendimentos": "Atendimentos"})
        st.dataframe(tabela_faixa, hide_index=True, height=300, column_config={"Taxa (%)": st.column_config.NumberColumn(format="%.1f")},
                     alt=f"Equipes na faixa {escolhida}")
        with st.container(horizontal=True):
            if st.button("Voltar ao gráfico", icon=":material/arrow_back:", key="est_faixa_voltar"):
                st.session_state.pop("est_faixa", None)
                st.rerun()
            exportar.botao_excel("Baixar Excel", tabela_faixa, "equipes_faixa", fonte, chave="est_faixa_excel")
        st.caption(f"Ordenadas da menor para a maior taxa de {rotulo.lower()}. Use para escolher onde apoiar primeiro.")
    else:
        selecao = alt.selection_point(name="faixa_sel", fields=["faixa"])
        rosca = alt.Chart(freq).mark_arc(innerRadius=50, cursor="pointer").encode(
            theta="equipes:Q", color=alt.Color("faixa:N", title="Faixa", sort=list(freq["faixa"]), legend=alt.Legend(orient="bottom", columns=1),
                                                 scale=alt.Scale(range=["#d62728", "#ff7f0e", "#2ca02c"])),
            tooltip=["faixa", "equipes", alt.Tooltip("percentual:Q", format=".1f", title="%")]).add_params(selecao)
        evento = st.altair_chart(rosca, on_select="rerun", key="est_rosca", alt=f"Gráfico de rosca com a frequência de equipes por faixa de {rotulo}")
        clicada = (evento.selection.get("faixa_sel") or []) if evento and evento.selection else []
        if clicada and clicada[0].get("faixa") in FAIXAS:
            st.session_state["est_faixa"] = clicada[0]["faixa"]
            st.rerun()
        ui.legenda("a divisão das equipes em três faixas de preenchimento (Baixa < 50%, Moderada 50–80%, Alta ≥ 80%); cada fatia é a fração de equipes. "
                   "**Clique numa fatia** para ver quais são as equipes.",
                   "fatia vermelha grande = muitas equipes precisando de apoio.",
                   "mesmas faixas da função `fn_classificar_completude` do banco; é critério ilustrativo, não meta oficial.")

# ---------------------------------------------------------------- 5 e 6: correlacoes
c5, c6 = st.columns(2)
with c5, st.container(border=True):
    st.markdown("**5. Correlação entre duas variáveis**")
    opcoes = list(d.VARIAVEIS)
    # Os dois eixos nunca podem ser a mesma variavel: cada seletor nao oferece a que o outro ja usa.
    atual_y = st.session_state.get("est_y", col)
    if atual_y not in opcoes:
        atual_y = col
    # Padrao: Deficiencia no X (com o indicador escolhido, Raca/cor por padrao, no Y). Nao abre no % de ACS: a diferenca
    # por tipo de profissional e premissa do gerador (H10), sem fonte empirica; o % de ACS segue escolhivel, como contexto.
    padrao_x = "deficiencia_pct" if atual_y != "deficiencia_pct" else "raca_pct"
    atual_x = st.session_state.get("est_x", padrao_x)
    if atual_x not in opcoes or atual_x == atual_y:
        atual_x = padrao_x
        st.session_state["est_x"] = atual_x
    st.session_state["est_x"], st.session_state["est_y"] = atual_x, atual_y
    with st.container(horizontal=True):
        vx = st.selectbox("Eixo X", opcoes_sem(opcoes, atual_y), format_func=d.VARIAVEIS.get, key="est_x")
        vy = st.selectbox("Eixo Y", opcoes_sem(opcoes, vx), format_func=d.VARIAVEIS.get, key="est_y")
    r = d.correlacao(eq, vx, vy)
    pontos = alt.Chart(eq).mark_circle(size=40, opacity=0.6).encode(
        x=alt.X(f"{vx}:Q", title=d.VARIAVEIS[vx], scale=alt.Scale(zero=False)),
        y=alt.Y(f"{vy}:Q", title=d.VARIAVEIS[vy], scale=alt.Scale(zero=False)), color=alt.Color("distrito:N", title="Distrito"),
        tooltip=["nome_equipe", "distrito", alt.Tooltip(f"{vx}:Q", format=".1f"), alt.Tooltip(f"{vy}:Q", format=".1f")])
    reta = alt.Chart(eq).transform_regression(vx, vy).mark_line(color="black").encode(x=f"{vx}:Q", y=f"{vy}:Q")
    grafico = pontos + reta if "pearson" in r else pontos
    st.altair_chart(grafico, alt=f"Dispersão de {d.VARIAVEIS[vx]} contra {d.VARIAVEIS[vy]} por equipe, com reta de regressão")
    ui.legenda("cada ponto é uma equipe, posicionada pelos dois indicadores escolhidos acima; a reta preta é o ajuste linear.",
               "pontos acompanhando a reta subindo = as duas variáveis crescem juntas; descendo = uma cresce quando a outra cai; nuvem sem forma = sem relação.")
    if "pearson" in r:
        sig = "significativa" if r["p_pearson"] < 0.05 else "não significativa"
        st.caption(f"Pearson r = {formatar_dec(r['pearson'], 2)} ({d.forca(r['pearson'])}, {sig} a 5%, p {_p(r['p_pearson'])}); "
                   f"Spearman ρ = {formatar_dec(r['spearman'], 2)}; n = {r['n']} equipes. Correlação não é causalidade.")

with c6, st.container(border=True):
    st.markdown("**6. Matriz de correlação**")
    metodo = st.segmented_control("Coeficiente", ["pearson", "spearman"], default="pearson", required=True, key="est_metodo",
                                  format_func=str.capitalize)
    mc = d.matriz_correlacao(eq, metodo)
    calor = alt.Chart(mc).mark_rect().encode(
        x=alt.X("var_x:N", title=None, sort=None), y=alt.Y("var_y:N", title=None, sort=None),
        color=alt.Color("r:Q", scale=alt.Scale(scheme="redblue", domain=[-1, 1]), title="r"),
        tooltip=["var_x", "var_y", alt.Tooltip("r:Q", format=".2f")])
    texto = alt.Chart(mc).mark_text(fontSize=11).encode(x=alt.X("var_x:N", sort=None), y=alt.Y("var_y:N", sort=None),
                                                       text=alt.Text("r:Q", format=".2f"),
                                                       color=alt.condition("abs(datum.r) > 0.6", alt.value("white"), alt.value("black")))
    st.altair_chart((calor + texto).properties(height=340), alt="Mapa de calor das correlações entre as variáveis das equipes")
    ui.legenda("a correlação (de −1 a +1) de cada variável com todas as outras; o número em cada quadrado é o coeficiente.",
               "azul = as variáveis sobem juntas; vermelho = uma sobe e a outra desce; branco = sem relação. A diagonal é sempre 1 (a variável consigo mesma).",
               "correlação não é causalidade.")

# ---------------------------------------------------------------- 7: tendencia temporal
with st.container(border=True):
    st.markdown(f"**7. Tendência mensal** · {rotulo} entre as equipes (média, mediana e faixa de ± 1 desvio padrão)")
    serie = d.serie_mensal(mes_filtrado, chave, inicio, fim_mes)
    if serie.empty:
        st.info("Sem meses no período.", icon=":material/info:")
    else:
        banda = alt.Chart(serie).mark_area(opacity=0.2).encode(x=alt.X("mes:N", title="Mês"), y=alt.Y("inferior:Q", title="Taxa de pergunta (%)"), y2="superior:Q")
        longo = serie.melt(id_vars=["mes", "equipes", "dp"], value_vars=["media", "mediana"], var_name="medida", value_name="valor")
        longo["medida"] = longo["medida"].map({"media": "Média", "mediana": "Mediana"})
        linhas_t = alt.Chart(longo).mark_line(point=True).encode(
            x="mes:N", y="valor:Q", color=alt.Color("medida:N", title=None),
            tooltip=["mes", "medida", alt.Tooltip("valor:Q", format=".1f"), alt.Tooltip("dp:Q", title="Desvio padrão", format=".1f"), "equipes"])
        st.altair_chart(banda + linhas_t, alt=f"Evolução mensal da média e da mediana da taxa de {rotulo} entre as equipes")
        t = d.tendencia(serie)
        if t:
            direcao = "alta" if t["inclinacao"] > 0 else "queda"
            sig = "estatisticamente significativa" if t["p"] < 0.05 else "não significativa (pode ser oscilação)"
            ui.legenda("a média e a mediana mensais da taxa entre as equipes; a faixa sombreada vai de −1 a +1 desvio padrão.",
                       "linhas subindo = o preenchimento está melhorando ao longo dos meses; caindo = piorando; faixa larga = equipes muito diferentes entre si.")
            st.caption(f"Reta de tendência: {direcao} de {formatar_dec(abs(t['inclinacao']), 2)} p.p. por mês, {sig} a 5% "
                       f"(p {_p(t['p'])}, R² = {formatar_dec(t['r2'], 2)}). Por equipe e mês o n é pequeno: a faixa é larga.")

# ---------------------------------------------------------------- tabela de medidas
st.subheader("Medidas por indicador")
tabela = d.tabela_medidas(eq)
num = {c: st.column_config.NumberColumn(format="%.1f") for c in ["Média", "Mediana", "Variância", "Desvio padrão", "CV (%)",
                                                                   "Mínimo", "Q1", "Q3", "Máximo"]}
st.dataframe(tabela, hide_index=True, column_config={**num, "Assimetria": st.column_config.NumberColumn(format="%.2f")})
moda_n = d.moda_discreta(eq["atendimentos"])
st.caption("Variância e desvio padrão amostrais (divisor n − 1), em pontos percentuais. CV = desvio padrão ÷ média. "
           f"Moda do número de atendimentos por equipe (variável discreta): {', '.join(formatar_int(v) for v in moda_n[:3]) or '—'}.")
exportar.botao_excel("Baixar Excel (medidas e equipes)", {"medidas": tabela, "equipes": eq}, "estatistica", fonte, chave="est_excel")
