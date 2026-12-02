import altair as alt
import streamlit as st

from src.app import dados, ui
from src.app.estatistica import formatar_int

fonte = ui.fonte_atual()
t = dados.territorio(fonte)

def _pct(k, n):
    return round(100 * k / n, 1) if n else None


if dados.total_atendimentos(fonte) > 0:
    ini, fim = ui.filtro_periodo(fonte, "visao_geral")
    r = dados.resumo(fonte, ini, fim)
    if r["atendimentos"] == 0:
        st.info("Não há atendimentos no período escolhido. Amplie as datas ou use o atalho **Tudo**.",
                icon=":material/event_busy:", title="Sem atendimentos no período")
    else:
        with st.container(horizontal=True):
            st.metric("Atendimentos", formatar_int(r["atendimentos"]), border=True)
            st.metric("Raça/cor preenchida", f"{_pct(r['perguntou_raca'], r['atendimentos']):.1f}%".replace(".", ","), border=True,
                      help="Parcela dos atendimentos em que a pergunta de raça/cor foi feita.")
            st.metric("Deficiência preenchida", f"{_pct(r['perguntou_deficiencia'], r['atendimentos']):.1f}%".replace(".", ","), border=True)
            st.metric("Equipes · Unidades", f"{formatar_int(t['esf_ativas'])} · {formatar_int(t['unidades'])}", border=True,
                      help="Equipes de Saúde da Família ativas e unidades de saúde do Recife (CNES).")
        st.subheader("Preenchimento por distrito sanitário")
        pd_ = dados.por_distrito(fonte, ini, fim).assign(
            raca=lambda d: 100 * d["perguntou_raca"] / d["atendimentos"], defi=lambda d: 100 * d["perguntou_deficiencia"] / d["atendimentos"])
        st.dataframe(pd_[["distrito", "atendimentos", "raca", "defi"]].rename(columns={
            "distrito": "Distrito", "atendimentos": "Atendimentos", "raca": "Raça/cor", "defi": "Deficiência"}),
            hide_index=True, width="stretch", alt="Preenchimento de raça/cor e deficiência por distrito sanitário",
            column_config={"Raça/cor": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
                           "Deficiência": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
                           "Atendimentos": st.column_config.NumberColumn(format="%d")})
        ui.legenda("de cada 100 atendimentos, quantos tiveram raça/cor e deficiência perguntadas, em cada distrito.",
                   "barra mais cheia = melhor preenchimento. Compare os distritos pela barra, não pela contagem de atendimentos.",
                   "taxas com poucos atendimentos são instáveis; a página Equidade e qualidade mostra os intervalos de confiança.")
else:
    with st.container(horizontal=True):
        st.metric("Unidades de saúde", formatar_int(t["unidades"]), border=True, help="Estabelecimentos SUS do Recife no CNES.")
        st.metric("Equipes cadastradas", formatar_int(t["equipes"]), border=True)
        st.metric("Equipes ESF ativas", formatar_int(t["esf_ativas"]), border=True,
                  help="Equipes de Saúde da Família sem data de desativação e com unidade em um Distrito Sanitário.")
        st.metric("Distritos sanitários", t["distritos"], border=True)
    st.info("A fonte pública traz o território e a linha de base, sem atendimentos. Escolha **Dados estatísticos** ou **PEC** na barra lateral "
            "para ver o preenchimento por distrito.", icon=":material/info:")

st.subheader("Território e linha de base do Recife")
st.caption("Dados reais do CNES e do Censo 2022; não dependem dos atendimentos.")
col1, col2 = st.columns(2)
with col1, st.container(border=True):
    st.subheader("Unidades por distrito sanitário")
    por_dist = dados.unidades_por_distrito(fonte)
    st.altair_chart(
        alt.Chart(por_dist).mark_bar().encode(
            x=alt.X("distrito:N", title="Distrito sanitário"), y=alt.Y("unidades:Q", title="Unidades"),
            tooltip=["distrito", "unidades"]),
        alt=f"Unidades de saúde por distrito sanitário; o maior tem {int(por_dist['unidades'].max())}")
    ui.legenda("quantas unidades de saúde cadastradas no CNES existem em cada um dos 8 distritos sanitários.",
               "barra mais alta = distrito com mais unidades. Compara a oferta de serviços entre territórios.",
               f"{formatar_int(t['unidades_sem_distrito'])} unidades não têm distrito no CNES e ficam fora deste gráfico. "
               "Quantidade de unidades não mede tamanho da população atendida.")
with col2, st.container(border=True):
    st.subheader("Equipes por tipo")
    tipos = dados.equipes_por_tipo(fonte).head(12)
    st.altair_chart(
        alt.Chart(tipos).mark_bar().encode(
            y=alt.Y("tipo:N", sort="-x", title=None), x=alt.X("equipes:Q", title="Equipes"), tooltip=["tipo", "equipes"]),
        alt="Equipes de saúde cadastradas por tipo de equipe")
    ui.legenda("quantas equipes existem de cada tipo (por exemplo, Saúde da Família, Atenção Primária, apoio multiprofissional).",
               "barra mais longa = tipo mais frequente. As equipes de Saúde da Família são as que a análise de equidade acompanha.")

col3, col4 = st.columns(2)
raca = dados.censo_raca(fonte)
defi = dados.censo_deficiencia(fonte)
if raca.empty or defi.empty:
    st.warning("Esta fonte ainda não tem a referência do Censo carregada. Rode `python -m src.etl.carregar_api`.",
               icon=":material/database:", title="Sem linha de base")
    st.stop()
with col3, st.container(border=True):
    st.subheader(f"População por raça/cor (Censo {int(raca['ano'].iloc[0])})")
    total = int(raca["populacao"].sum())
    raca = raca.assign(pct=100 * raca["populacao"] / total)
    st.altair_chart(
        alt.Chart(raca).mark_bar().encode(
            x=alt.X("pct:Q", title="% da população"), y=alt.Y("raca_cor:N", sort="-x", title=None),
            tooltip=["raca_cor", alt.Tooltip("populacao:Q", format=",.0f"), alt.Tooltip("pct:Q", format=".1f")]),
        alt="Distribuição percentual da população do Recife por raça/cor no Censo 2022")
    ui.legenda("como a população do Recife se declara por raça/cor no Censo 2022 (IBGE).",
               "cada barra é a porcentagem da população. É a referência para comparar com o que as equipes registram nos atendimentos.")
    negra = 100 * raca.loc[raca["raca_cor"].isin(["Preta", "Parda"]), "populacao"].sum() / total
    st.caption(f"Pretos e pardos: {negra:.1f}%".replace(".", ",") + " da população (padrão IBGE). Referência municipal, não por distrito.")
with col4, st.container(border=True):
    st.subheader("Pessoas com deficiência (2 anos ou mais)")
    total_def = defi.loc[defi["e_total"], "populacao"]
    tipos_def = defi[~defi["e_total"]].assign(tipo=lambda d: d["tipo_dificuldade"].str.extract(r"para (\w+(?: \w+)?)")[0])
    st.altair_chart(
        alt.Chart(tipos_def).mark_bar().encode(
            x=alt.X("populacao:Q", title="Pessoas"), y=alt.Y("tipo:N", sort="-x", title=None),
            tooltip=[alt.Tooltip("tipo_dificuldade:N", title="Dificuldade"), alt.Tooltip("populacao:Q", format=",.0f")]),
        alt="Pessoas com cada tipo de dificuldade permanente no Recife, Censo 2022")
    ui.legenda("quantas pessoas de 2 anos ou mais declararam cada tipo de dificuldade permanente (ver, ouvir, andar, entender...).",
               "barra mais longa = dificuldade mais comum. É a referência para a taxa de deficiência esperada nos atendimentos.")
    if len(total_def):
        st.caption(f"Total oficial: {formatar_int(int(total_def.iloc[0]))} pessoas. Os tipos **não** devem ser somados: "
                   "uma pessoa pode ter mais de um.")

sem = dados.unidades_sem_distrito(fonte)
with st.expander(f"Achado de qualidade: {len(sem)} unidades sem Distrito Sanitário no CNES"):
    st.caption("São hospitais, laboratórios e outros estabelecimentos que não pertencem a um distrito. A lacuna foi mantida "
               "como veio da fonte, para a Secretaria ver e resolver na origem.")
    st.dataframe(sem, hide_index=True, alt="Unidades de saúde sem distrito sanitário no CNES")


with st.expander("Atualização dos dados públicos"):
    atual = dados.atualizacoes()
    rotulos = {"ok": "Em dia", "defasado": "Defasado", "sem_registro": "Sem registro"}
    st.dataframe(
        atual.assign(situacao=atual["situacao"].map(rotulos))[["descricao", "atualizado_em", "idade_dias", "limite_dias", "situacao", "ultimo_status"]]
        .rename(columns={"descricao": "Conjunto", "atualizado_em": "Verificado em", "idade_dias": "Idade (dias)", "limite_dias": "Limite (dias)",
                         "situacao": "Situação", "ultimo_status": "Última tentativa"}),
        hide_index=True, alt="Idade de cada conjunto de dados públicos e se está dentro do limite",
        column_config={"Verificado em": st.column_config.DatetimeColumn(format="DD/MM/YYYY", timezone="America/Recife")})
    st.caption("Idade = dias desde a última verificação bem-sucedida. O CNES é atualizado todo mês; o Censo 2022 e os limites dos distritos "
               "mudam raramente. A atualização roda de forma agendada (veja `.github/workflows/`) e reprova arquivos vazios ou incompletos "
               "antes de aceitá-los.")
