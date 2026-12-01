"""Assistente de perguntas: pergunta em texto ou pronta -> consulta segura sobre as views agregadas (sem IA generativa)."""
import altair as alt
import streamlit as st

from src.app import assistente as A
from src.app import dados, exportar, ui

fonte = ui.fonte_atual()
tem_atendimentos = dados.total_atendimentos(fonte) > 0
POR_TITULO = {p.titulo: p for p in A.PERGUNTAS}

st.info("Digite uma pergunta ou escolha uma pronta. O assistente reconhece **palavras-chave** e roda uma consulta pronta, "
        "de leitura, sobre dados **agregados** (por distrito, equipe ou mês). **Não usa IA generativa**, não envia nada para fora "
        "e nunca mostra dado individual.", icon=":material/smart_toy:", title="Como funciona")

with st.form("ass_form", border=False):
    with st.container(horizontal=True, vertical_alignment="bottom"):
        texto = st.text_input("Sua pergunta", placeholder="Ex.: quais equipes têm menor preenchimento de raça/cor?", key="ass_texto")
        enviar = st.form_submit_button("Perguntar", type="primary", icon=":material/search:")
pronta = st.pills("Ou escolha uma pergunta pronta", list(POR_TITULO), selection_mode="single", key="ass_pronta")

sugestoes: list = []
if enviar and texto.strip():
    encontrada, sugestoes = A.interpretar(texto)
    st.session_state["ass_id"] = encontrada.id if encontrada else None
    st.session_state["ass_nao_entendi"] = encontrada is None
    st.session_state["ass_pronta_ant"] = pronta
elif pronta and pronta != st.session_state.get("ass_pronta_ant"):        # escolheu uma pronta (mudou desde a ultima vez)
    st.session_state["ass_id"] = POR_TITULO[pronta].id
    st.session_state["ass_nao_entendi"] = False
    st.session_state["ass_pronta_ant"] = pronta

if st.session_state.get("ass_nao_entendi"):
    st.warning("Não reconheci essa pergunta. Tente com palavras como *equipe*, *distrito*, *risco*, *profissional*, *deficiência* "
               "ou *atualização*, ou escolha uma das perguntas prontas acima.", icon=":material/help:", title="Não entendi")

if st.session_state.get("ass_id"):
    pergunta = A.POR_ID[st.session_state["ass_id"]]
    st.subheader(pergunta.titulo)
    if pergunta.exige_atendimentos and not tem_atendimentos:
        st.info("Esta pergunta precisa de atendimentos, e a fonte pública não os tem. Escolha **Dados estatísticos** ou **PEC** na barra lateral.",
                icon=":material/info:")
        st.stop()
    try:
        resposta = A.responder(pergunta, dados, fonte)
    except Exception as erro:          # banco indisponivel ou view ausente: mensagem clara em vez de tela quebrada
        st.error(f"Não consegui consultar os dados agora ({type(erro).__name__}). Tente novamente em instantes.", icon=":material/error:")
        st.stop()
    st.markdown(resposta.texto)
    if not resposta.vazia:
        if resposta.grafico:
            tipo, x, y, rotulo = resposta.grafico
            base = alt.Chart(resposta.tabela)
            if tipo == "linha":
                grafico = base.mark_line(point=True).encode(x=alt.X(f"{x}:N", title=x), y=alt.Y(f"{y}:Q", title=rotulo),
                                                            tooltip=list(resposta.tabela.columns))
            else:
                grafico = base.mark_bar().encode(y=alt.Y(f"{x}:N", sort="-x", title=None), x=alt.X(f"{y}:Q", title=rotulo),
                                                 tooltip=list(resposta.tabela.columns))
            with st.container(border=True):
                st.altair_chart(grafico, alt=f"{pergunta.titulo} ({rotulo})")
                ui.legenda(f"a resposta à pergunta acima, em gráfico: **{rotulo}**.",
                           "linha = evolução no tempo (suba = aumentou); barras = comparação entre itens (mais longa = maior valor). A tabela abaixo traz os mesmos números.")
        st.dataframe(resposta.tabela, hide_index=True, alt=f"Tabela da resposta: {pergunta.titulo}")
        exportar.botao_excel("Baixar Excel", {"Resposta": resposta.tabela}, f"assistente_{pergunta.id}", fonte, chave="ass_excel")
    st.caption(f"Fonte do dado: {pergunta.consulta} · fonte selecionada: {fonte}.")
    if sugestoes:
        st.markdown("**Perguntas parecidas:** " + " · ".join(f"*{s.titulo}*" for s in sugestoes))
