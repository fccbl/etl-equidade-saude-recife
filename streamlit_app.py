"""EquiDados v2 - ponto de entrada. Rodar:  streamlit run streamlit_app.py

Navegacao, seletor de fonte (api | mock | pec) e selo da fonte ficam aqui; o conteudo, em src/app/paginas/.
"""
import streamlit as st

st.set_page_config(page_title="EquiDados · Equidade em saúde", page_icon=":material/health_metrics:", layout="wide")

from src.app import acesso, ui  # noqa: E402  (depois do set_page_config)
from src.core.config import FONTE_PADRAO, FONTES  # noqa: E402

with st.sidebar:
    st.markdown("### EquiDados")
    st.segmented_control(
        "Fonte de dados", options=list(FONTES), default=FONTE_PADRAO, required=True, key="fonte",
        bind="query-params", format_func=lambda f: {"api": "Pública", "mock": "Simulação", "pec": "PEC"}[f],
        help="Pública: CNES, IBGE e Dados Recife (sem atendimentos). Simulação: dados sintéticos. "
             "PEC: dado real importado pelo gerente.")
    usuario = acesso.usuario_atual()
    if usuario:
        st.caption(f":material/person: {usuario.email} · {usuario.papel}")

paginas = [
    st.Page("src/app/paginas/visao_geral.py", title="Visão geral", icon=":material/dashboard:", default=True,
            help="Território real do Recife: unidades, equipes e distritos (CNES), e a linha de base do Censo 2022."),
    st.Page("src/app/paginas/equidade.py", title="Equidade e qualidade", icon=":material/balance:",
            help="Taxa de pergunta de raça/cor, deficiência, orientação e gênero, por profissional, distrito e mês."),
    st.Page("src/app/paginas/equipes.py", title="Equipes", icon=":material/groups:",
            help="Equipes de Saúde da Família com menor taxa de preenchimento, para priorizar apoio e capacitação."),
    st.Page("src/app/paginas/risco.py", title="Risco", icon=":material/warning:",
            help="Equipes com maior probabilidade de baixo preenchimento no próximo mês, com as métricas e os limites do modelo."),
    st.Page("src/app/paginas/validacao.py", title="Validação", icon=":material/rule:",
            help="Os dados reproduzem as proporções de referência? Testes por categoria e por variável, com tolerância."),
    st.Page("src/app/paginas/agente.py", title="Perguntar", icon=":material/chat:",
            help="Perguntas em português sobre os dados da fonte escolhida, respondidas por um modelo local."),
    st.Page("src/app/paginas/metodologia.py", title="Metodologia", icon=":material/menu_book:",
            help="Definições, fontes, regras de qualidade e limites dos dados."),
]
if usuario and usuario.e_gerente:
    paginas.insert(6, st.Page("src/app/paginas/importar.py", title="Importar dados", icon=":material/upload_file:",
                              help="Envio, validação e publicação de arquivos do PEC. Somente gerentes."))

pagina = st.navigation(paginas, position="top")
st.title(pagina.title, icon=pagina.icon)
ui.selo_da_fonte(ui.fonte_atual())
st.session_state["usuario"] = usuario
pagina.run()
