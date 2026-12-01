"""Dashboard de ML do EquiDados (Machine Learning I e Projeto 3). Roda SEM banco: le os CSVs de ml/data/.

    streamlit run ml/dashboard/dashboard.py          ou          docker compose up dashboard

Abas: previsoes do proximo mes (filtros e capacidade ajustavel), modelos e metricas, KPI justo por equipe, e as metricas do
Projeto 3 (preenchimento de raca/cor, deficiencia, orientacao e genero) com filtros. Dados SINTETICOS: demonstracao da tecnica.
"""
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parents[2]
RES = RAIZ / "ml" / "data" / "resultados"
SITE = "https://sites.google.com/cesar.school/equidados/sobre-o-projeto"
COR, COR2, ALERTA, CINZA = "#4527A0", "#26A69A", "#E53935", "#9E9E9E"

st.set_page_config(page_title="EquiDados · ML", page_icon=":material/insights:", layout="wide")


@st.cache_data(show_spinner=False)
def carregar() -> dict:
    ler = lambda nome, **kw: pd.read_csv(RES / nome, **kw)
    d = {"meta": json.loads((RES / "meta.json").read_text(encoding="utf-8")),
         "previsao": ler("previsao_proximo_mes.csv", dtype={"equipe": str, "distrito": str}),
         "holdout": ler("holdout.csv"), "cv": ler("cv_padrao.csv"), "melhores": ler("melhores.csv"), "busca": ler("busca.csv"),
         "kpi": ler("kpi_equipes.csv", dtype={"equipe": str, "distrito": str}), "kpi_validade": ler("kpi_validade.csv")}
    a = pd.read_csv(RAIZ / "ml" / "data" / "atendimentos_mock.csv.gz", parse_dates=["data_hora_atendimento"],
                    dtype={"codigo_equipe": str, "distrito_sanitario_codigo": str})
    a["mes"] = a["data_hora_atendimento"].dt.strftime("%Y-%m")
    d["atend"] = a
    return d


def so(df: pd.DataFrame, coluna: str, valores: list) -> pd.DataFrame:
    """Filtra pelas opcoes escolhidas; sem escolha, devolve tudo."""
    return df[df[coluna].isin(valores)] if valores else df


def pct(x: float, casas: int = 1) -> str:
    return f"{100 * x:.{casas}f}%".replace(".", ",")


def dec(x: float, casas: int = 3) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


try:
    D = carregar()
except FileNotFoundError:
    st.error("Resultados não encontrados em `ml/data/resultados/`. Rode `python -m ml.exportar_resultados`.")
    st.stop()
meta, prev, hold, kpi = D["meta"], D["previsao"], D["holdout"], D["kpi"]

st.title("EquiDados · Machine Learning")
st.caption("Quais equipes de Saúde da Família terão **baixo preenchimento** dos campos de equidade no mês seguinte? "
           f"[Site do projeto]({SITE}) · CESAR School · Machine Learning I e Projeto 3")
st.warning("Os dados são **sintéticos** (o dado real do PEC é sigiloso). Os resultados demonstram a técnica e **não são achado sobre o Recife**.",
           icon=":material/science:", title="Dados simulados")

t1, t2, t3, t4, t5 = st.tabs(["Previsões", "Modelos e métricas", "KPI justo", "Métricas do Projeto 3", "Sobre"])

# ------------------------------------------------------------------ previsoes
with t1:
    mes_prev = prev["mes_previsto"].iloc[0]
    st.subheader(f"Equipes a priorizar em {mes_prev}")
    c1, c2, c3 = st.columns([1, 1, 2])
    cap = c1.slider("Capacidade de apoio por mês (% das equipes)", 5, 50, int(100 * meta["capacidade"]), step=5,
                    help="Quantas equipes a gestão consegue apoiar. É um parâmetro de gestão, não um dado.")
    dist = c2.multiselect("Distrito", sorted(prev["distrito"].unique()), placeholder="Todos")
    pmin = c3.slider("Probabilidade mínima de baixo preenchimento", 0, 100, 0, step=5, format="%d%%")
    p = prev.copy()
    k = int(np.ceil(cap / 100 * len(p)))
    p["posição"] = np.arange(1, len(p) + 1)
    p["risco alto"] = p["posição"] <= k
    vista = so(p[p["probabilidade"] * 100 >= pmin], "distrito", dist)
    with st.container(horizontal=True):
        st.metric("Equipes no filtro", f"{len(vista)} de {len(p)}", border=True)
        st.metric("Em risco alto (capacidade)", f"{int(vista['risco alto'].sum())}", border=True, help=f"As {cap}% de maior probabilidade do total.")
        st.metric("Probabilidade média", pct(vista["probabilidade"].mean()) if len(vista) else "—", border=True)
        st.metric("Modelo", meta["escolhido"], border=True, help="Escolhido pela validação cruzada temporal, antes de olhar o teste.")
    g1, g2 = st.columns(2)
    with g1, st.container(border=True):
        st.markdown("**15 equipes de maior risco no filtro**")
        top = vista.head(15).assign(equipe_rotulo=lambda x: x["equipe"] + " (D" + x["distrito"] + ")")
        st.altair_chart(alt.Chart(top).mark_bar(color=COR).encode(
            y=alt.Y("equipe_rotulo:N", sort="-x", title=None), x=alt.X("probabilidade:Q", title="probabilidade", axis=alt.Axis(format="%")),
            tooltip=["equipe", "distrito", alt.Tooltip("probabilidade:Q", format=".1%"), alt.Tooltip("comp_t:Q", format=".1%")]),
            alt="As 15 equipes com maior probabilidade de baixo preenchimento")
    with g2, st.container(border=True):
        st.markdown("**Distribuição das probabilidades**")
        st.altair_chart(alt.Chart(vista).mark_bar(color=COR2).encode(
            x=alt.X("probabilidade:Q", bin=alt.Bin(maxbins=20), title="probabilidade", axis=alt.Axis(format="%")), y=alt.Y("count()", title="equipes")),
            alt="Histograma das probabilidades de baixo preenchimento")
    tabela = vista.rename(columns={"equipe": "INE", "distrito": "Distrito", "comp_t": "Índice no último mês", "probabilidade": "Probabilidade"})
    st.dataframe(tabela[["posição", "INE", "Distrito", "Índice no último mês", "Probabilidade", "risco alto"]], hide_index=True,
                 column_config={"Probabilidade": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent"),
                                "Índice no último mês": st.column_config.NumberColumn(format="percent")},
                 alt="Equipes ordenadas pela probabilidade de baixo preenchimento")
    st.download_button("Baixar lista (CSV)", tabela.to_csv(index=False).encode("utf-8"), f"previsao_{mes_prev}.csv", "text/csv",
                       icon=":material/download:")

# ------------------------------------------------------------------ modelos
with t2:
    st.subheader("Modelos, validação e baselines")
    rec = next(c for c in hold.columns if c.startswith("recall_top"))
    prc = next(c for c in hold.columns if c.startswith("precisao_top"))
    metricas = {"AUC": "auc", "AUC precisão-revocação": "pr_auc", f"Revocação no top {int(100 * meta['capacidade'])}%": rec,
                f"Precisão no top {int(100 * meta['capacidade'])}%": prc}
    escolha = st.segmented_control("Métrica no holdout", list(metricas), default="AUC", required=True, key="metrica")
    col = metricas[escolha]
    h = hold.sort_values(col)
    h["cor"] = h["tipo"].map({"baseline": "baseline", "escolhido": "escolhido (validação cruzada)", "modelo": "modelo"})
    base = alt.Chart(h).encode(y=alt.Y("modelo:N", sort=None, title=None), color=alt.Color(
        "cor:N", title=None, scale=alt.Scale(domain=["baseline", "modelo", "escolhido (validação cruzada)"], range=[CINZA, COR, ALERTA])))
    barras = base.mark_circle(size=90).encode(x=alt.X(f"{col}:Q", title=escolha, scale=alt.Scale(zero=False)),
                                              tooltip=["modelo", alt.Tooltip(f"{col}:Q", format=".3f")])
    if col == "auc":
        barras = base.mark_rule(strokeWidth=3).encode(x="auc_ic_baixo:Q", x2="auc_ic_alto:Q") + barras
    st.altair_chart(barras, alt=f"{escolha} de cada modelo e baseline no holdout temporal")
    st.caption("Holdout: " + ", ".join(meta["meses_teste"]) + f" (depois do treino, {meta['n_teste']} equipes-mês). Barras horizontais = IC 95% do AUC "
               "por bootstrap de equipes. **Nenhum modelo supera a média histórica**: os intervalos se sobrepõem.")
    st.dataframe(hold[["modelo", "tipo", "auc", "auc_ic_baixo", "auc_ic_alto", "pr_auc", rec, prc]].round(3).sort_values("auc", ascending=False),
                 hide_index=True, alt="Métricas de todos os modelos no holdout")
    st.markdown("**Validação cruzada temporal e busca de hiperparâmetros**")
    m = D["melhores"].merge(D["cv"][["modelo", "auc_medio"]], on="modelo").rename(columns={"auc_medio": "auc_padrão", "auc_cv": "auc_após_busca"})
    st.dataframe(m[["modelo", "busca", "combinacoes", "auc_padrão", "auc_após_busca", "auc_cv_desvio", "params"]].round(3), hide_index=True,
                 alt="Melhor combinação de hiperparâmetros de cada modelo")
    st.altair_chart(alt.Chart(D["busca"]).mark_circle(opacity=.6, size=45, color=COR2).encode(
        x=alt.X("auc_medio:Q", title="AUC médio na validação cruzada", scale=alt.Scale(zero=False)), y=alt.Y("modelo:N", title=None),
        tooltip=["modelo", "params", alt.Tooltip("auc_medio:Q", format=".3f")]), alt="Todas as combinações de hiperparâmetros testadas")

# ------------------------------------------------------------------ KPI justo
with t3:
    st.subheader("KPI justo: preenchimento comparado com o esperado para o contexto")
    st.caption("Cada equipe é comparada com o índice esperado pelo seu mix de profissionais, de idades e volume. Só aparece **abaixo** ou **acima** quando "
               "o intervalo de 95% exclui zero.")
    f1, f2 = st.columns(2)
    dk = f1.multiselect("Distrito", sorted(kpi["distrito"].unique()), placeholder="Todos", key="kpi_d")
    sk = f2.multiselect("Situação", ["abaixo do esperado", "dentro do esperado", "acima do esperado"], placeholder="Todas", key="kpi_s")
    kv = so(so(kpi, "distrito", dk), "situacao", sk)
    cmp_ = meta["comparacao_rankings"]
    with st.container(horizontal=True):
        st.metric("Equipes no filtro", len(kv), border=True)
        st.metric("Abaixo do esperado", int((kv["situacao"] == "abaixo do esperado").sum()), border=True)
        st.metric("Acima do esperado", int((kv["situacao"] == "acima do esperado").sum()), border=True)
        st.metric("Correlação de postos bruto × ajustado", dec(cmp_["spearman_postos"]), border=True,
                  help="Perto de 1: no mock o ajuste muda pouco o ranking, porque o mix de ACS é parecido entre equipes.")
    cores = alt.Scale(domain=["abaixo do esperado", "dentro do esperado", "acima do esperado"], range=[ALERTA, CINZA, COR2])
    kv = kv.assign(kpi_pp=100 * kv["kpi_ajustado"], ic_baixo_pp=100 * kv["ic_baixo"], ic_alto_pp=100 * kv["ic_alto"])
    st.altair_chart(alt.Chart(kv).mark_circle(size=40, opacity=.75).encode(
        x=alt.X("atendimentos:Q", title="atendimentos da equipe no período", scale=alt.Scale(zero=False)),
        y=alt.Y("kpi_pp:Q", title="KPI ajustado (p.p. em relação ao esperado)"), color=alt.Color("situacao:N", scale=cores, title=None),
        tooltip=["equipe", "distrito", "situacao", alt.Tooltip("kpi_pp:Q", format=".1f"), alt.Tooltip("ic_baixo_pp:Q", format=".1f"),
                 alt.Tooltip("ic_alto_pp:Q", format=".1f"), alt.Tooltip("observado:Q", format=".1%"), alt.Tooltip("esperado:Q", format=".1%")]),
        alt="KPI ajustado de cada equipe em função do número de atendimentos")
    st.dataframe(kv.rename(columns={"equipe": "INE", "distrito": "Distrito", "observado": "Índice observado", "esperado": "Índice esperado",
                                    "kpi_pp": "KPI ajustado (p.p.)", "situacao": "Situação"})[
        ["INE", "Distrito", "atendimentos", "Índice observado", "Índice esperado", "KPI ajustado (p.p.)", "Situação"]].round(3),
        hide_index=True, alt="KPI ajustado por equipe")
    with st.expander("Como o KPI é calculado e o que o contexto explica"):
        coef = pd.Series(meta["coeficientes_contexto"]).rename({"acs": "% ACS", "idoso": "% 60+", "crianca": "% menores de 10", "ln_n": "log(volume)",
                                                                 "indice_mes": "tendência do mês"})
        st.markdown("Regressão linear do índice da equipe-mês sobre o contexto; o **resíduo médio da equipe** (ponderado pelo volume) é o KPI, com "
                    "encolhimento para equipes de pouco volume. Efeito de cada variável no índice (pontos percentuais por unidade):")
        st.bar_chart((coef * 100).rename("p.p."), horizontal=True)
        st.dataframe(D["kpi_validade"].rename(columns={"medida": "Medida", "auc": "AUC para prever o mês seguinte"}).round(3), hide_index=True,
                     alt="Poder preditivo do KPI ajustado e do índice bruto")

# ------------------------------------------------------------------ metricas do Projeto 3
with t4:
    st.subheader("Preenchimento dos campos de equidade (Projeto 3)")
    a = D["atend"]
    f1, f2, f3 = st.columns(3)
    meses = sorted(a["mes"].unique())
    ini, fim = f1.select_slider("Período", options=meses, value=(meses[0], meses[-1]))
    dprof = f2.multiselect("Profissional", sorted(a["profissional_tipo"].unique()), placeholder="Todos")
    ddist = f3.multiselect("Distrito", sorted(a["distrito_sanitario_codigo"].unique()), placeholder="Todos", key="p3_d")
    v = a[(a["mes"] >= ini) & (a["mes"] <= fim)]
    v = so(so(v, "profissional_tipo", dprof), "distrito_sanitario_codigo", ddist)
    adulto = v["idade"] >= 10
    campos = {"Raça/cor": v["raca_cor"].notna(), "Deficiência": v["tem_deficiencia"].notna(),
              "Orientação sexual (10+)": v["deseja_informar_orientacao_sexual"].notna()[adulto],
              "Identidade de gênero (10+)": v["deseja_informar_identidade_genero"].notna()[adulto]}
    taxa = pd.Series({k: float(s.mean()) for k, s in campos.items()}) if len(v) else pd.Series(dtype=float)
    with st.container(horizontal=True):
        st.metric("Atendimentos", f"{len(v):,}".replace(",", "."), border=True)
        for k, val in taxa.items():
            st.metric(k, pct(val), border=True, help="Taxa de pergunta: 'Não deseja informar' conta como preenchido; vazio = não perguntou.")
    if len(v):
        c1, c2 = st.columns(2)
        with c1, st.container(border=True):
            st.markdown("**Por campo e por mês**")
            longo = pd.concat([v.assign(campo=k, ok=campos[k].reindex(v.index)).dropna(subset=["ok"])[["mes", "campo", "ok"]] for k in campos])
            serie = longo.groupby(["mes", "campo"])["ok"].mean().reset_index()
            st.altair_chart(alt.Chart(serie).mark_line(point=True).encode(x=alt.X("mes:N", title=None), y=alt.Y("ok:Q", title="taxa", axis=alt.Axis(format="%")),
                                                                         color=alt.Color("campo:N", title=None)), alt="Taxa de pergunta por campo ao longo dos meses")
        with c2, st.container(border=True):
            st.markdown("**Por distrito**")
            idx = v.assign(raca=v["raca_cor"].notna()).groupby("distrito_sanitario_codigo")["raca"].mean().reset_index()
            st.altair_chart(alt.Chart(idx).mark_bar(color=COR).encode(x=alt.X("distrito_sanitario_codigo:N", title="distrito"),
                                                                     y=alt.Y("raca:Q", title="taxa de pergunta de raça/cor", axis=alt.Axis(format="%"))),
                            alt="Taxa de pergunta de raça/cor por distrito")
        n_equipes = v["codigo_equipe"].nunique()
        st.caption(f"{n_equipes} equipes no filtro. Compare distritos pela taxa, nunca pela contagem.")

# ------------------------------------------------------------------ sobre
with t5:
    st.subheader("Sobre")
    st.markdown(f"""
**Problema.** A Secretaria de Saúde do Recife quer priorizar apoio às equipes de Saúde da Família que menos preenchem raça/cor, deficiência,
orientação sexual e identidade de gênero. O preenchimento é um **KPI para o gestor**, então precisa ser justo.

**Alvo.** Índice composto da equipe no mês seguinte **abaixo de 50%** (faixa *Baixa* da função `fn_classificar_completude` do banco).

**Validação.** Holdout temporal ({', '.join(meta['meses_teste'])}) e validação cruzada temporal com {meta['n_folds']} dobras no treino
({', '.join(meta['meses_treino'])}). K-Fold aleatório e leave-one-out foram descartados por vazamento temporal e por equipe.

**Resultado honesto.** Os modelos (KNN, árvore, Random Forest, AdaBoost, regressão logística e gradient boosting) ficam entre 0,957 e 0,965 de AUC no holdout,
**sem superar a média histórica da própria equipe** (0,966). A prevalência do alvo cai de {pct(meta['prevalencia_treino'], 0)} no treino para
{pct(meta['prevalencia_teste'], 0)} no teste, o que explica a superestimação do risco nas faixas médias.

**Limitações.** Dados sintéticos; 7 meses; 3 dobras; deficiência fora do modelo. Nada aqui é decisão: é demonstração da técnica.

Código, notebooks (`notebooks/`) e MLflow (`mlflow ui`) estão no repositório. [Site do projeto]({SITE}).
""")
