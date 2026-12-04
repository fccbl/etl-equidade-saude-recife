"""Rastreio no MLflow (area tecnica): confere os numeros da tela Risco com o treino registrado no servidor MLflow.

So le: o painel nao depende do MLflow (o servidor gratuito dorme). Se ele nao responder, a pagina avisa e oferece tentar de novo.
"""
import pandas as pd
import streamlit as st

from src.app import dados, mlflow_rastreio, ui

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)
ex = dados.ml_execucao(fonte)
if ex is None:
    st.info(f"Ainda não há modelo treinado para esta fonte. Rode `python -m ml.executar --fonte {fonte}`.",
            icon=":material/model_training:", title="Sem execução de ML")
    st.stop()

met = pd.DataFrame(ex["metricas"]["modelos"])
ctrl = ex["metricas"].get("controle_negativo")
principal = met[met["tipo"] == "modelo"].iloc[0]
recall_col = next(c for c in met.columns if c.startswith("recall_top"))
prec_col = next(c for c in met.columns if c.startswith("precisao_top"))
st.caption(f"Treino do modelo de risco gravado no banco para a fonte **{fonte}**, que prevê **{ex['mes_previsto']}**.")

base_ml = mlflow_rastreio.url_base()
if not base_ml:
    st.info("O endereço do MLflow não está configurado neste ambiente (variável `MLFLOW_PUBLIC_URL`).",
            icon=":material/cloud_off:", title="MLflow não configurado")
    st.stop()

with st.spinner("Consultando o MLflow (se o servidor estiver dormindo, leva até 1 minuto para acordar)…"):
    run_ml = mlflow_rastreio.buscar_run(base_ml, fonte, ex["mes_previsto"])
st.caption(":material/info: **O que mostra:** os números da tela **Risco de baixo preenchimento**, lidos do servidor MLflow, onde o treino fica registrado "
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

