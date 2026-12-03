import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from src.app import dados, exportar, filtros, mlflow_rastreio, ui
from src.app.estatistica import formatar_dec, formatar_int

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

ex = dados.ml_execucao(fonte)
if ex is None:
    st.info(f"Ainda não há modelo treinado para esta fonte. Rode `python -m ml.executar --fonte {fonte}`.",
            icon=":material/model_training:", title="Sem execução de ML")
    st.stop()

if ex["sintetico"]:
    st.warning("Este modelo foi treinado em dados **estatísticos (sintéticos)**. Mostra que o pipeline funciona e como seria a priorização; "
               "**não é um achado sobre o Recife**. O resultado depende de como o mock foi construído (desigualdade persistente "
               "entre equipes) e deve ser refeito com o PEC real.", icon=":material/science:", title="Demonstração da técnica")
st.caption("Pergunta: com o que se sabe até o último mês, quais equipes terão **baixo preenchimento** (índice composto < 50%) no mês seguinte? "
           "Serve para priorizar apoio e capacitação de **equipes**, não para avaliar pessoas.")

met = pd.DataFrame(ex["metricas"]["modelos"])
ctrl = ex["metricas"].get("controle_negativo")
pred = dados.ml_predicoes(fonte, int(ex["id_execucao"]))
principal = met[met["tipo"] == "modelo"].iloc[0]
hist = met[met["modelo"].str.startswith("Média histórica")].iloc[0]
persist = met[met["modelo"].str.startswith("Persistência")].iloc[0]
recall_col = next(c for c in met.columns if c.startswith("recall_top"))
prec_col = next(c for c in met.columns if c.startswith("precisao_top"))
cap = int(round(100 * ex["metricas"]["capacidade"]))

with st.container(horizontal=True):
    st.metric("Mês previsto", ex["mes_previsto"], border=True, help="Mês seguinte ao último observado.")
    st.metric("Equipes em risco alto", f"{int(pred['risco_alto'].sum())} de {len(pred)}", border=True,
              help=f"As {cap}% de maior probabilidade: a capacidade de apoio por mês é um parâmetro, não um dado.")
    st.metric("AUC no teste", f"{principal['auc']:.2f}".replace(".", ","), border=True,
              help="1,0 = separa perfeitamente; 0,5 = acaso. Teste em meses posteriores aos do treino.")
    st.metric(f"Equipes baixas captadas no top {cap}%", f"{100 * principal[recall_col]:.0f}%", border=True,
              help="Dos casos de baixo preenchimento, a parcela que está entre as equipes sinalizadas.")
    if ctrl:
        st.metric("AUC no controle negativo", f"{ctrl['auc_media']:.2f}".replace(".", ","), border=True,
                  help="Mesmo pipeline num cenário sem desigualdade entre equipes. Deve ficar perto de 0,5.")

ganho = principal["auc"] - hist["auc"]
if ganho < 0.02:
    st.info(f"O modelo ({formatar_dec(principal['auc'], 3)}) **praticamente empata** com a média histórica da própria equipe "
            f"({formatar_dec(hist['auc'], 3)}), e supera a persistência do último mês ({formatar_dec(persist['auc'], 3)}) por "
            f"{formatar_dec(principal['auc'] - persist['auc'], 3)}. Aqui, olhar o histórico da equipe já resume quase todo o sinal. "
            "Isso é esperado: no mock a desigualdade entre equipes é persistente por construção.",
            icon=":material/insights:", title="O que o modelo acrescenta")
else:
    st.info(f"O modelo supera a melhor referência simples em {formatar_dec(ganho, 3)} de AUC.",
            icon=":material/insights:", title="O que o modelo acrescenta")

st.subheader("Quais equipes priorizar")
st.caption(":material/info: **O que mostra:** as equipes de Saúde da Família ordenadas pela probabilidade de terem **baixo preenchimento** (índice < 50%) no mês previsto. "
           "**Como ler:** a barra é a probabilidade estimada pelo modelo (quanto mais cheia, maior o risco); *Índice no último mês* é o preenchimento atual; "
           "*Risco alto* marca as equipes que cabem na capacidade de apoio. **Cuidado:** é uma priorização, não um diagnóstico: o apoio vale para a equipe, não para pessoas.")
c_cap, c_prob = st.columns(2)
cap_sel = c_cap.slider("Capacidade de apoio por mês (% das equipes)", 5, 50, cap, step=5, key="risco_capacidade",
                       help="Quantas equipes a gestão consegue apoiar por mês. É um parâmetro de gestão, não um dado: "
                            "muda só quantas equipes ficam marcadas como risco alto, não a probabilidade do modelo.")
prob_min = c_prob.slider("Probabilidade mínima de baixo preenchimento", 0, 100, 0, step=5, format="%d%%", key="risco_prob_min")
pred = pred.sort_values("posicao").reset_index(drop=True)
pred["risco_alto"] = pred["posicao"] <= int(np.ceil(cap_sel / 100 * len(pred)))      # a posicao ja vem ordenada pela probabilidade
vista = filtros.cascata(pred[100 * pred["probabilidade"] >= prob_min], [("Distrito", "distrito"), ("Unidade", "unidade"), ("Equipe", "nome_equipe")], "risco")
somente_alto = st.toggle("Somente risco alto", value=False, key="risco_alto")
if somente_alto:
    vista = vista[vista["risco_alto"]]
with st.container(horizontal=True):
    st.metric("Equipes no filtro", f"{len(vista)} de {len(pred)}", border=True)
    st.metric("Em risco alto (capacidade)", f"{int(vista['risco_alto'].sum())}", border=True,
              help=f"As {cap_sel}% de maior probabilidade do total de equipes.")
    st.metric("Probabilidade média", formatar_dec(100 * vista["probabilidade"].mean(), 1) + "%" if len(vista) else "—", border=True)
g1, g2 = st.columns(2)
with g1, st.container(border=True):
    st.markdown("**15 equipes de maior risco no filtro**")
    top = vista.head(15).assign(rotulo=lambda x: x["codigo_equipe"] + " (D" + x["distrito"].fillna("?") + ")")
    st.altair_chart(alt.Chart(top).mark_bar(color="#4a1d96").encode(
        y=alt.Y("rotulo:N", sort="-x", title=None), x=alt.X("probabilidade:Q", title="probabilidade", axis=alt.Axis(format="%")),
        tooltip=["nome_equipe", "distrito", alt.Tooltip("probabilidade:Q", format=".1%")]),
        alt="As 15 equipes com maior probabilidade de baixo preenchimento")
with g2, st.container(border=True):
    st.markdown("**Distribuição das probabilidades**")
    st.altair_chart(alt.Chart(vista).mark_bar(color="#0f8b7a").encode(
        x=alt.X("probabilidade:Q", bin=alt.Bin(maxbins=20), title="probabilidade", axis=alt.Axis(format="%")), y=alt.Y("count()", title="equipes")),
        alt="Histograma das probabilidades de baixo preenchimento")
st.dataframe(
    vista.assign(probabilidade=100 * vista["probabilidade"], comp_ultimo=100 * vista["comp_ultimo"])
        [["posicao", "codigo_equipe", "nome_equipe", "unidade", "distrito", "probabilidade", "comp_ultimo", "risco_alto"]]
        .rename(columns={"posicao": "Posição", "codigo_equipe": "INE", "nome_equipe": "Equipe", "unidade": "Unidade",
                         "distrito": "Distrito", "probabilidade": "Prob. de baixo preenchimento",
                         "comp_ultimo": "Índice no último mês", "risco_alto": "Risco alto"}),
    hide_index=True, alt="Equipes ordenadas pela probabilidade de baixo preenchimento no próximo mês",
    column_config={"Prob. de baixo preenchimento": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f%%"),
                   "Índice no último mês": st.column_config.NumberColumn(format="%.0f%%")})
with st.container(horizontal=True):
    st.download_button("Baixar lista (CSV)", vista.to_csv(index=False).encode("utf-8"),
                       f"risco_{fonte}_{ex['mes_previsto']}.csv", "text/csv", icon=":material/download:")
    exportar.botao_excel("Baixar Excel (lista e métricas)", {"Equipes": vista, "Métricas do modelo": met.drop(columns=["tipo"], errors="ignore")},
                         f"risco_{ex['mes_previsto']}", fonte, chave="risco_excel")

st.subheader("Quão bem o modelo funciona")
st.caption(":material/info: **O que mostra:** o modelo e três referências simples comparados no teste (meses depois do treino). "
           "**Como ler:** *AUC* 1,0 = separa perfeitamente quem terá baixo preenchimento, 0,5 = acaso; *Revocação* = fração das equipes baixas captadas pelas sinalizadas; "
           "*Precisão* = fração das sinalizadas que de fato ficam baixas; *Brier* menor = probabilidades mais bem calibradas. "
           "**Cuidado:** se o modelo não supera a *Média histórica*, olhar o histórico da equipe já basta.")
tabela = met.rename(columns={
    "modelo": "Modelo / referência", "auc": "AUC", "pr_auc": "AUC precisão-revocação", recall_col: f"Revocação (top {cap}%)",
    prec_col: f"Precisão (top {cap}%)", "brier": "Brier"})[["Modelo / referência", "AUC", "AUC precisão-revocação",
                                                           f"Revocação (top {cap}%)", f"Precisão (top {cap}%)", "Brier"]]
st.dataframe(tabela, hide_index=True, alt="Métricas do modelo e das referências simples no conjunto de teste",
             column_config={c: st.column_config.NumberColumn(format="%.3f") for c in tabela.columns[1:]})
st.caption(f"Treino: {', '.join(ex['meses_treino'])}. Teste: {', '.join(ex['meses_teste'])} (sempre depois do treino). "
           f"Prevalência de equipes baixas no teste: {100 * float(ex['prevalencia_teste']):.0f}%. "
           f"{formatar_int(ex['metricas'].get('n_treino', 0))} linhas de treino e {formatar_int(ex['metricas'].get('n_teste', 0))} de teste.")

imp = pd.DataFrame(ex["importancias"]["permutacao"]).head(8)
with st.container(border=True):
    st.markdown("**O que mais pesa na previsão** (queda de AUC ao embaralhar a variável no teste)")
    st.altair_chart(alt.Chart(imp).mark_bar().encode(
        y=alt.Y("variavel:N", sort="-x", title=None), x=alt.X("queda_auc:Q", title="Queda de AUC"),
        tooltip=["variavel", alt.Tooltip("queda_auc:Q", format=".4f")]), alt="Importância das variáveis do modelo por permutação")
    ui.legenda("quanto o AUC do modelo cai quando uma variável é embaralhada; as variáveis são as informações que o modelo usa.",
               "barra mais longa = variável de que o modelo mais depende. `*_hist` = média da equipe até o mês; `acs_hist` = proporção de atendimentos de ACS.",
               "importância não é causa.")

st.subheader("KPI justo: preenchimento comparado com o esperado")
kpi = dados.ml_kpi_justo(fonte, int(ex["id_execucao"]))
resumo_kpi = (ex["metricas"] or {}).get("kpi") or {}
if kpi.empty:
    st.info(f"Esta execução do modelo é anterior ao KPI justo. Rode `python -m ml.executar --fonte {fonte}` para gerá-lo.",
            icon=":material/model_training:", title="KPI justo ainda não calculado")
else:
    st.caption(":material/info: **O que mostra:** o índice de preenchimento de cada equipe comparado com o que seria **esperado para o contexto dela** "
               "(proporção de ACS, de idosos e de crianças, volume de atendimentos e mês). **Como ler:** cada ponto é uma equipe; abaixo de zero, "
               "a equipe preenche menos do que o esperado; acima, mais. A equipe só aparece como *abaixo* ou *acima do esperado* quando o intervalo de 95% "
               "exclui zero, e equipes com poucos atendimentos são puxadas para perto de zero. **Cuidado:** é uma comparação entre **equipes**, "
               "não avalia pessoas, e com dados sintéticos demonstra a técnica.")
    f1, f2 = st.columns(2)
    dist_kpi = f1.multiselect("Distrito", sorted(kpi["distrito"].dropna().unique()), placeholder="Todos", key="kpi_distrito")
    sit_kpi = f2.multiselect("Situação", ["abaixo do esperado", "dentro do esperado", "acima do esperado"], placeholder="Todas", key="kpi_situacao")
    kv = kpi[kpi["distrito"].isin(dist_kpi)] if dist_kpi else kpi
    kv = kv[kv["situacao"].isin(sit_kpi)] if sit_kpi else kv
    comp_rank = resumo_kpi.get("comparacao_rankings") or {}
    with st.container(horizontal=True):
        st.metric("Equipes no filtro", f"{len(kv)} de {len(kpi)}", border=True)
        st.metric("Abaixo do esperado", int((kv["situacao"] == "abaixo do esperado").sum()), border=True,
                  help="O intervalo de 95% do KPI fica inteiro abaixo de zero.")
        st.metric("Acima do esperado", int((kv["situacao"] == "acima do esperado").sum()), border=True,
                  help="O intervalo de 95% do KPI fica inteiro acima de zero.")
        if comp_rank.get("spearman_postos") is not None:
            st.metric("Correlação de postos bruto × ajustado", formatar_dec(comp_rank["spearman_postos"], 3), border=True,
                      help="Perto de 1: nesta base o ajuste muda pouco o ranking, porque o mix de ACS é parecido entre as equipes.")
    cores = alt.Scale(domain=["abaixo do esperado", "dentro do esperado", "acima do esperado"], range=["#E53935", "#9E9E9E", "#26A69A"])
    kg = kv.assign(kpi_pp=100 * kv["kpi_ajustado"].astype(float), ic_baixo_pp=100 * kv["ic_baixo"].astype(float),
                   ic_alto_pp=100 * kv["ic_alto"].astype(float), observado=kv["observado"].astype(float), esperado=kv["esperado"].astype(float))
    with st.container(border=True):
        st.markdown("**KPI ajustado de cada equipe** (pontos percentuais em relação ao esperado)")
        st.altair_chart(alt.Chart(kg).mark_circle(size=40, opacity=.75).encode(
            x=alt.X("atendimentos:Q", title="atendimentos da equipe no período", scale=alt.Scale(zero=False)),
            y=alt.Y("kpi_pp:Q", title="KPI ajustado (p.p. em relação ao esperado)"), color=alt.Color("situacao:N", scale=cores, title=None),
            tooltip=["codigo_equipe", "nome_equipe", "distrito", "situacao", alt.Tooltip("kpi_pp:Q", format=".1f"),
                     alt.Tooltip("ic_baixo_pp:Q", format=".1f"), alt.Tooltip("ic_alto_pp:Q", format=".1f"),
                     alt.Tooltip("observado:Q", format=".1%"), alt.Tooltip("esperado:Q", format=".1%")]),
            alt="KPI ajustado de cada equipe em função do número de atendimentos")
    st.dataframe(
        kg.assign(observado=100 * kg["observado"], esperado=100 * kg["esperado"])
          [["posicao_ajustada", "codigo_equipe", "nome_equipe", "distrito", "atendimentos", "observado", "esperado", "kpi_pp", "situacao"]]
          .rename(columns={"posicao_ajustada": "Posição", "codigo_equipe": "INE", "nome_equipe": "Equipe", "distrito": "Distrito",
                           "atendimentos": "Atendimentos", "observado": "Índice observado", "esperado": "Índice esperado",
                           "kpi_pp": "KPI ajustado (p.p.)", "situacao": "Situação"}),
        hide_index=True, alt="KPI justo por equipe, da mais abaixo do esperado para a mais acima",
        column_config={"Índice observado": st.column_config.NumberColumn(format="%.0f%%"),
                       "Índice esperado": st.column_config.NumberColumn(format="%.0f%%"),
                       "KPI ajustado (p.p.)": st.column_config.NumberColumn(format="%.1f")})
    coef = resumo_kpi.get("coeficientes_contexto")
    if coef:
        with st.expander("Como o KPI é calculado e o que o contexto explica"):
            nomes = {"acs": "% de ACS", "idoso": "% de 60 anos ou mais", "crianca": "% de menores de 10 anos", "ln_n": "log do volume",
                     "indice_mes": "tendência do mês"}
            st.markdown("Uma regressão linear do índice de cada equipe em cada mês sobre o contexto; a **média dos resíduos da equipe** (ponderada "
                        "pelo volume) é o KPI, com encolhimento para equipes de pouco volume. Efeito de cada variável no índice "
                        "(pontos percentuais por unidade):")
            st.bar_chart(pd.Series({nomes.get(k, k): 100 * v for k, v in coef.items()}, name="p.p."), horizontal=True)
            valid = resumo_kpi.get("validade_preditiva")
            if valid:
                st.dataframe(pd.DataFrame(valid).rename(columns={"medida": "Medida", "auc": "AUC para prever o mês seguinte"}),
                             hide_index=True, alt="Poder preditivo do KPI ajustado e do índice bruto",
                             column_config={"AUC para prever o mês seguinte": st.column_config.NumberColumn(format="%.3f")})

st.subheader("Rastreio no MLflow")
base_ml = mlflow_rastreio.url_base()
if base_ml:
    with st.spinner("Consultando o MLflow (se o servidor estiver dormindo, leva até 1 minuto para acordar)…"):
        run_ml = mlflow_rastreio.buscar_run(base_ml, fonte, ex["mes_previsto"])
    st.caption(":material/info: **O que mostra:** os mesmos números desta página, lidos do servidor MLflow, onde o treino fica registrado "
               "(parâmetros, métricas, gráficos e o modelo no Model Registry). **Como ler:** a coluna *Confere* marca os valores iguais nos dois lugares. "
               "**Cuidado:** o servidor gratuito dorme; se não responder, use os links abaixo e aguarde cerca de um minuto.")
    if run_ml:
        valores = {"AUC": principal["auc"], "AUC precisão-revocação": principal["pr_auc"], "Revocação (top da capacidade)": principal[recall_col],
                   "Precisão (top da capacidade)": principal[prec_col], "Brier": principal["brier"],
                   "Prevalência no teste": float(ex["prevalencia_teste"]), "AUC no controle negativo": ctrl["auc_media"] if ctrl else None}
        comp = pd.DataFrame(mlflow_rastreio.comparar(valores, run_ml))
        if comp.empty:
            st.info("O run foi encontrado, mas sem métricas comparáveis.", icon=":material/help:")
        else:
            todos = bool(comp["Confere"].all())
            (st.success if todos else st.warning)(
                f"Run **{run_ml.nome}** encontrado no MLflow: {'todas as métricas conferem' if todos else 'há métricas diferentes (o treino foi refeito?)'}.",
                icon=":material/check_circle:" if todos else ":material/difference:")
            st.dataframe(comp, hide_index=True, alt="Métricas desta tela comparadas com as registradas no MLflow",
                         column_config={"Nesta tela": st.column_config.NumberColumn(format="%.3f"), "No MLflow": st.column_config.NumberColumn(format="%.3f"),
                                        "Confere": st.column_config.CheckboxColumn(disabled=True)})
            versao_ml = run_ml.parametros.get("versao_parametros")
            if versao_ml:
                st.caption(f"Versão dos dados do treino registrado: {versao_ml}.")
    else:
        st.info("Não consegui ler o MLflow agora (o servidor pode estar acordando, ou ainda não tem este treino). Ele já foi chamado: "
                "espere alguns segundos e tente de novo.", icon=":material/cloud_off:", title="MLflow sem resposta")
        st.button("Tentar de novo", icon=":material/refresh:", key="mlflow_de_novo")
    with st.container(horizontal=True):
        for rotulo, destino in mlflow_rastreio.links(base_ml, run_ml).items():
            st.link_button(rotulo, destino, icon=":material/open_in_new:")
    st.caption("Os botões abrem o **MLflow** numa página nova, com tema escuro. Em **Experimentos**, a aba *Runs* lista cada treino com suas métricas "
               "(escolha um para ver parâmetros e gráficos); em **Modelos registrados** ficam as versões do modelo. É uma ferramenta de consulta: "
               "nada que você fizer lá altera este painel. Se a página abrir vazia ou com erro, o servidor gratuito ainda está acordando: "
               "espere cerca de um minuto e recarregue.")

with st.expander("Como funciona e quais os limites"):
    st.markdown(
        "- **Alvo**: índice composto do mês seguinte < 50% (média das taxas de pergunta de raça/cor, deficiência, orientação e gênero; "
        "os dois últimos só para 10+). É a faixa *Baixa* da função `fn_classificar_completude`.\n"
        "- **Variáveis**: só informação até o mês atual (índice, histórico, volume, proporção de ACS e de idosos, distrito). "
        "O mês previsto nunca entra (há teste automático contra vazamento).\n"
        "- **Avaliação**: temporal (teste em meses depois do treino) e comparada com referências simples. O modelo principal "
        "(regressão logística) foi escolhido **antes** de olhar o teste.\n"
        "- **Controle negativo**: o mesmo pipeline num cenário *sem* desigualdade persistente entre equipes deve dar AUC perto de 0,5. "
        "Se desse alto, o pipeline estaria vazando informação. A prevalência ali é baixa (~2%), então o número oscila.\n"
        "- **Limites**: por equipe e mês há poucos atendimentos (cerca de 8 a 25); o mock tem desigualdade persistente por construção; "
        "dado real pode ter menos persistência. Refazer o treino com o PEC real antes de qualquer decisão.")
