"""EquiDados v2 - ponto de entrada. Rodar:  streamlit run streamlit_app.py

Navegacao, seletor de fonte (api | mock | pec) e selo da fonte ficam aqui; o conteudo, em src/app/paginas/.
"""
import streamlit as st

st.set_page_config(page_title="EquiDados · Equidade em saúde", page_icon=":material/health_metrics:", layout="wide")

from src.app import acesso, ui  # noqa: E402  (depois do set_page_config)
from src.core import papeis  # noqa: E402
from src.core.config import fonte_padrao, fontes_habilitadas, modulo_academico, validar_ambiente  # noqa: E402

try:
    validar_ambiente()              # recusa configuracoes inseguras de producao (modo dev, conta dona)
except RuntimeError as erro:
    st.error(str(erro), icon=":material/gpp_bad:", title="Configuração insegura")
    st.stop()

usuario = acesso.usuario_atual()
acesso.exigir_login(usuario)        # em producao: nada aparece antes do login e da autorizacao

AJUDA_FONTE = {"api": "Pública: CNES, IBGE e Dados Recife (sem atendimentos).",
               "mock": "Simulação: dados sintéticos.",
               "pec": "PEC: dado real importado pelo administrador."}

with st.sidebar:
    st.markdown("### EquiDados")
    st.segmented_control(
        "Fonte de dados", options=fontes_habilitadas(), default=fonte_padrao(), required=True, key="fonte",
        bind="query-params", format_func=lambda f: {"api": "Pública", "mock": "Simulação", "pec": "PEC"}[f],
        help=" ".join(AJUDA_FONTE[f] for f in fontes_habilitadas()))
    if usuario:
        st.caption(f":material/person: {usuario.email} · {usuario.papel}")
        if acesso.email_logado():
            st.button("Sair", on_click=st.logout, icon=":material/logout:", width="stretch")

paginas = [
    st.Page("src/app/paginas/visao_geral.py", title="Visão geral", icon=":material/dashboard:", default=True,
            help="Território real do Recife: unidades, equipes e distritos (CNES), e a linha de base do Censo 2022."),
    st.Page("src/app/paginas/equidade.py", title="Equidade e qualidade", icon=":material/balance:",
            help="Taxa de pergunta de raça/cor, deficiência, orientação e gênero, por profissional, distrito e mês."),
    st.Page("src/app/paginas/mapas.py", title="Mapas", icon=":material/map:",
            help="Mapa por distrito (indicador à escolha) e mapa das unidades de saúde, coloridas pela faixa de preenchimento."),
    st.Page("src/app/paginas/equipes.py", title="Equipes", icon=":material/groups:",
            help="Equipes de Saúde da Família com menor taxa de preenchimento, para priorizar apoio e capacitação."),
    st.Page("src/app/paginas/consultas.py", title="Consultas", icon=":material/table_chart:",
            help="Visão vw_equidade_distrital (Etapa 04): indicadores por distrito, com filtro e comparação com a referência."),
    st.Page("src/app/paginas/estatistica.py", title="Estatística", icon=":material/query_stats:",
            help="Média, mediana, moda, variância, desvio padrão, distribuições, correlações e tendência das equipes, com filtros."),
    st.Page("src/app/paginas/consultas_avancadas.py", title="Consultas avançadas", icon=":material/manage_search:",
            help="As 4 consultas avançadas da Etapa 04 (anti join, full outer join e subconsultas), com parâmetros e o SQL à vista."),
    st.Page("src/app/paginas/risco.py", title="Risco", icon=":material/warning:",
            help="Equipes com maior probabilidade de baixo preenchimento no próximo mês, com as métricas e os limites do modelo."),
    st.Page("src/app/paginas/assistente.py", title="Assistente", icon=":material/smart_toy:",
            help="Perguntas em texto ou prontas sobre os dados agregados, com gráfico, tabela e Excel. Sem IA generativa."),
    st.Page("src/app/paginas/validacao.py", title="Validação", icon=":material/rule:",
            help="Os dados reproduzem as proporções de referência? Testes por categoria e por variável, com tolerância."),
    st.Page("src/app/paginas/conciliacao.py", title="Conciliação", icon=":material/compare_arrows:",
            help="Cada número do relatório de validação ao lado do número obtido dos órgãos, com o que bate, o que difere e o que está em aberto."),
    st.Page("src/app/paginas/metodologia.py", title="Metodologia", icon=":material/menu_book:",
            help="Definições, fontes, regras de qualidade e limites dos dados."),
]
if not modulo_academico():          # versao final: Validacao e Conciliacao existem so para a disciplina
    paginas = [p for p in paginas if p.url_path not in ("validacao", "conciliacao")]
if usuario and usuario.pode(papeis.IMPORTAR_DADOS):
    paginas.insert(len(paginas) - 1, st.Page("src/app/paginas/importar.py", title="Importar dados", icon=":material/upload_file:",
                              help="Envio, validação e publicação de arquivos do PEC. Somente administradores."))

if usuario and usuario.pode(papeis.GERENCIAR_USUARIOS) and "mock" in fontes_habilitadas() and modulo_academico():
    paginas.insert(len(paginas) - 1, st.Page("src/app/paginas/gestao_dados.py", title="Gestão de dados", icon=":material/edit_note:",
                              help="CRUD de 4 tabelas, procedimentos, funções e triggers sobre os dados simulados. Somente administradores."))

if usuario and usuario.pode(papeis.GERENCIAR_USUARIOS):
    paginas.insert(len(paginas) - 1, st.Page("src/app/paginas/usuarios.py", title="Usuários", icon=":material/manage_accounts:",
                              help="Cadastro de e-mails e papéis. Somente administradores."))

pagina = st.navigation(paginas, position="top")
st.title(pagina.title, icon=pagina.icon)
ui.selo_da_fonte(ui.fonte_atual())
st.session_state["usuario"] = usuario
pagina.run()
