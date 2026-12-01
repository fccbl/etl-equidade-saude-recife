import pandas as pd
import streamlit as st

from src.app import dados, exportar
from src.core.datasource import obter_engine
from src.core.papeis import IMPORTAR_DADOS
from src.importer import exemplo
from src.importer import servico as S

usuario = st.session_state.get("usuario")
if not usuario or not usuario.pode(IMPORTAR_DADOS):        # a autorizacao real tambem e refeita no servico
    st.error("Somente administradores podem importar dados.", icon=":material/lock:")
    st.stop()

engine = obter_engine("pec", "v2_importador")

st.info("Esta página grava **somente na fonte PEC**, qualquer que seja a fonte escolhida na barra lateral. "
        "O arquivo deve ser **desidentificado** (sem nome, CPF, CNS, telefone ou endereço).",
        icon=":material/shield:", title="Importação do PEC")
try:
    equipes_exemplo = dados.equipes_para_exemplo("pec")
except Exception:                      # sem cadastro de equipes ainda: o exemplo usa um marcador
    equipes_exemplo = []

with st.expander("Como preencher a planilha (exemplo e guia das colunas)", expanded=False, icon=":material/help:"):
    st.markdown("Baixe o exemplo, **apague as linhas fictícias**, preencha com os atendimentos e salve como **CSV UTF-8**. "
                "O exemplo passa na validação, então serve de referência do que é aceito.")
    with st.container(horizontal=True):
        st.download_button("Baixar exemplo (CSV)", exemplo.modelo_csv(equipes_exemplo), "exemplo_importacao_pec.csv", "text/csv",
                           icon=":material/download:", key="imp_ex_csv")
        st.download_button("Baixar exemplo (Excel, com instruções)", exemplo.modelo_xlsx(equipes_exemplo),
                           "exemplo_importacao_pec.xlsx", exportar.MIME_XLSX, icon=":material/download:", key="imp_ex_xlsx")
    st.markdown("**Exemplo de preenchimento** (dados fictícios, 1 linha por atendimento)")
    st.dataframe(exemplo.linhas_exemplo(equipes_exemplo), hide_index=True, alt="Seis linhas fictícias de exemplo do arquivo de importação")
    st.markdown("**O que significa cada coluna**")
    st.dataframe(exemplo.tabela_guia(), hide_index=True, alt="Guia das colunas: obrigatoriedade, significado e valores aceitos",
                 column_config={"O que é": st.column_config.TextColumn(width="large"),
                                "Valores aceitos": st.column_config.TextColumn(width="large")})
    st.markdown("\n".join(f"- {linha[3:]}" for linha in exemplo.COMO_PREENCHER))
    st.caption("Formato completo e lista de erros possíveis: docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md")

arquivo = st.file_uploader("Arquivo CSV (UTF-8)", type=["csv"], key="imp_arquivo")
if st.button("Enviar e validar", type="primary", disabled=arquivo is None, icon=":material/fact_check:"):
    try:
        with st.spinner("Validando..."):
            st.session_state["imp_resultado"] = S.receber_arquivo(engine, arquivo.getvalue(), arquivo.name, usuario.email)
    except S.ErroImportacao as ex:
        st.error(str(ex))

res = st.session_state.get("imp_resultado")
if res:
    st.subheader(f"Lote {res['id_lote']}")
    if res.get("duplicado"):
        st.warning(res["mensagem"], icon=":material/content_copy:", title="Arquivo já recebido")
    elif res["status"] == "rejeitado":
        st.error(f"{res.get('total_erros', 0)} problema(s) bloqueiam a publicação. Corrija o arquivo e envie de novo.",
                 icon=":material/error:", title="Arquivo rejeitado")
        st.dataframe(pd.DataFrame(res.get("erros", [])), hide_index=True,
                     alt="Problemas encontrados no arquivo, com linha, coluna e mensagem")
        if res.get("total_erros", 0) > len(res.get("erros", [])):
            st.caption(f"Mostrando os primeiros {len(res['erros'])} de {res['total_erros']}.")
    elif res["status"] == "validado":
        st.success(f"{res['total_linhas']} linhas válidas. Nada foi publicado ainda.", icon=":material/check_circle:",
                   title="Arquivo validado")
        if res.get("total_avisos"):
            st.warning(f"{res['total_avisos']} aviso(s): não bloqueiam a publicação.", icon=":material/warning:")
            st.dataframe(pd.DataFrame(res.get("avisos", [])), hide_index=True, alt="Avisos da validação")
        publicar, descartar = st.columns(2)
        if publicar.button("Publicar lote", type="primary", width="stretch", icon=":material/publish:"):
            try:
                with st.spinner("Publicando..."):
                    S.publicar_lote(engine, res["id_lote"], usuario.email)
                st.cache_data.clear()
                st.session_state["imp_resultado"] = {"id_lote": res["id_lote"], "status": "publicado"}
                st.rerun()
            except S.ImportacaoEmAndamento as ex:
                st.warning(str(ex), icon=":material/hourglass_top:")
            except S.ErroImportacao as ex:
                st.error(str(ex))
        if descartar.button("Descartar", width="stretch", icon=":material/delete:"):
            S.descartar_lote(engine, res["id_lote"], usuario.email)
            st.session_state.pop("imp_resultado", None)
            st.rerun()
    elif res["status"] == "publicado":
        st.success("Lote publicado e ativo: já aparece na fonte PEC.", icon=":material/check_circle:")

st.subheader("Lotes")
lotes = pd.DataFrame(S.listar_lotes(engine))
if lotes.empty:
    st.caption("Nenhum lote ainda.")
else:
    st.dataframe(lotes, hide_index=True, alt="Histórico de lotes de importação", column_config={
        "criado_em": st.column_config.DatetimeColumn("Recebido", format="DD/MM/YYYY HH:mm", timezone="America/Recife"),
        "publicado_em": st.column_config.DatetimeColumn("Publicado", format="DD/MM/YYYY HH:mm", timezone="America/Recife"),
        "revertido_em": st.column_config.DatetimeColumn("Revertido", format="DD/MM/YYYY HH:mm", timezone="America/Recife")})
    ativos = lotes[lotes["status"] == "publicado"]["id_lote"].tolist()
    if ativos:
        with st.container(horizontal=True, vertical_alignment="bottom"):
            lote = st.selectbox("Lote ativo", ativos, key="imp_reverter_lote")
            if st.button("Reverter lote", icon=":material/undo:",
                         help="Desativa o lote (nada é apagado) e libera as chaves para reenviar o arquivo corrigido."):
                try:
                    S.reverter_lote(engine, int(lote), usuario.email)
                    st.cache_data.clear()
                    st.rerun()
                except S.ErroImportacao as ex:
                    st.error(str(ex))
