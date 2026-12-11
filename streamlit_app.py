"""EquiDados v2 - ponto de entrada. Rodar:  streamlit run streamlit_app.py

Navegacao, seletor de fonte (api | mock | pec) e selo da fonte ficam aqui; o conteudo, em src/app/paginas/.
"""
import streamlit as st

st.set_page_config(page_title="EquiDados · Equidade em saúde", page_icon=":material/health_metrics:", layout="wide")

from pathlib import Path  # noqa: E402

from src.app import acesso, dados, ui  # noqa: E402  (depois do set_page_config)
from src.core import papeis  # noqa: E402
from src.core.config import fonte_padrao, fontes_habilitadas, modulo_academico, validar_ambiente  # noqa: E402

try:
    validar_ambiente()              # recusa configuracoes inseguras de producao (modo dev, conta dona)
except RuntimeError as erro:
    st.error(str(erro), icon=":material/gpp_bad:", title="Configuração insegura")
    st.stop()

# Logo do projeto: coloque o arquivo em src/app/assets/logo.png (ou .svg). O logo.svg atual e provisorio (so o nome); troque pelo arquivo oficial mantendo o nome logo.*
_LOGO = next((a for a in (Path(__file__).parent / "src/app/assets").glob("logo.*") if a.suffix.lower() in {".png", ".svg", ".jpg", ".jpeg", ".webp"}), None)
if _LOGO:
    st.logo(str(_LOGO), size="large", link="https://sites.google.com/cesar.school/equidados/sobre-o-projeto")

usuario = acesso.usuario_atual()
acesso.exigir_login(usuario)        # em producao: nada aparece antes do login e da autorizacao

AJUDA_FONTE = {"api": "Pública: CNES, IBGE e Dados Recife (sem atendimentos).",
               "mock": "Dados estatísticos: dados sintéticos.",
               "pec": "PEC: dado real importado pelo administrador."}

with st.sidebar:
    st.segmented_control(
        "Fonte de dados", options=fontes_habilitadas(), default=fonte_padrao(), required=True, key="fonte",
        bind="query-params", format_func=lambda f: {"api": "Pública", "mock": "Dados estatísticos", "pec": "PEC"}[f],
        help=" ".join(AJUDA_FONTE[f] for f in fontes_habilitadas()))
    if usuario and usuario.pode(papeis.VER_TECNICO):                   # so o Super Admin ve a parte tecnica
        st.toggle("Modo técnico", key="tecnico", bind="query-params",
                  help="Mostra as páginas de estudo e de consulta (estatística, SQL, validação). Para o dia a dia, deixe desligado.")
    if usuario:
        quem = "Acesso de demonstração" if usuario.demo else usuario.email
        st.caption(f":material/person: {quem} · {papeis.ROTULOS.get(usuario.papel, usuario.papel)}")
        if acesso.email_logado():
            st.button("Sair", on_click=st.logout, icon=":material/logout:", width="stretch")
        elif usuario.demo:
            st.button("Sair", on_click=acesso.sair_demo, icon=":material/logout:", width="stretch")

def pg(arquivo: str, titulo: str, icone: str, ajuda: str, **kw) -> st.Page:
    return st.Page(f"src/app/paginas/{arquivo}.py", title=titulo, icon=f":material/{icone}:", help=ajuda, **kw)


# Menu enxuto, como na tela da API: 5 paginas para o cliente. As paginas tecnicas (estatistica, SQL, validacao...) ficam
# atras do "Modo tecnico", para nao assustar quem so quer ler os resultados.
principal: list[st.Page] = [
    pg("visao_geral", "Visão geral", "dashboard", "Resumo do preenchimento por distrito e o território do Recife (CNES e Censo 2022).", default=True),
    pg("equidade", "Equidade e qualidade", "balance", "Taxa de pergunta de raça/cor, deficiência, orientação e gênero, por distrito e mês, com a raça/cor comparada ao Censo 2022."),
    pg("mapas", "Mapas", "map", "Mapa por distrito (indicador à escolha) e mapa das unidades de saúde, coloridas pela faixa de preenchimento."),
    pg("equipes", "Equipes", "groups", "Equipes de Saúde da Família com menor taxa de preenchimento, para priorizar apoio e capacitação."),
    pg("risco", "Risco de baixo preenchimento", "warning", "Equipes com maior probabilidade de baixo preenchimento no próximo mês, com as métricas e os limites do modelo."),
]
# Ao escolher a fonte, so aparecem as telas que a fonte consegue alimentar:
#  - sem atendimentos (fonte publica, ou PEC sem lote ativo): so as telas de territorio (Visao geral e Mapas);
#  - com atendimentos mas sem modelo treinado para a fonte (ex.: PEC publicado, o ML so roda no mock): sem a tela Risco.
# Ao criar uma tela nova que dependa de atendimentos ou do modelo, acrescente o titulo dela nos conjuntos abaixo.
PRECISAM_DE_ATENDIMENTOS = {"Equidade e qualidade", "Equipes"}
PRECISAM_DE_MODELO = {"Risco de baixo preenchimento"}
_fonte_menu = ui.fonte_atual()
_tem_atendimentos = dados.total_atendimentos(_fonte_menu) > 0
_tem_modelo = _tem_atendimentos and dados.ml_execucao(_fonte_menu) is not None
_ocultas = (set() if _tem_atendimentos else PRECISAM_DE_ATENDIMENTOS) | (set() if _tem_modelo else PRECISAM_DE_MODELO)
principal = [p for p in principal if p.title not in _ocultas]
tecnicas: list[st.Page] = [
    pg("metodologia", "Metodologia", "menu_book", "Definições, fontes, regras de qualidade e limites dos dados."),
    pg("estatistica", "Estatística", "query_stats", "Média, mediana, moda, variância, desvio padrão, distribuições, correlações e tendência das equipes, com filtros."),
    pg("assistente", "Assistente", "smart_toy", "Perguntas em texto ou prontas sobre os dados agregados, com gráfico, tabela e Excel. Sem IA generativa."),
    pg("rastreio_mlflow", "Rastreio no MLflow", "science", "Confere os números da tela Risco com o treino registrado no MLflow (métricas, runs e modelos registrados)."),
    pg("consultas", "Consultas", "table_chart", "Visão vw_equidade_distrital (Etapa 04): indicadores por distrito, com filtro e comparação com a referência."),
    pg("consultas_avancadas", "Consultas avançadas", "manage_search", "As 4 consultas avançadas da Etapa 04 (anti join, full outer join e subconsultas), com parâmetros e o SQL à vista."),
]
if modulo_academico():              # versao final: Validacao, Conciliacao e Gestao de dados existem so para a disciplina
    tecnicas += [
        pg("validacao", "Validação", "rule", "Os dados reproduzem as proporções de referência? Testes por categoria e por variável, com tolerância."),
        pg("conciliacao", "Conciliação", "compare_arrows", "Cada número do relatório de validação ao lado do número obtido dos órgãos, com o que bate, o que difere e o que está em aberto."),
    ]
administracao: list[st.Page] = []
if usuario and usuario.pode(papeis.IMPORTAR_DADOS):
    administracao.append(pg("importar", "Importar dados", "upload_file", "Envio, validação e publicação de arquivos do PEC. Somente administradores."))
if usuario and usuario.pode(papeis.GERENCIAR_DADOS) and "mock" in fontes_habilitadas() and modulo_academico():
    administracao.append(pg("gestao_dados", "Gestão de dados", "edit_note", "CRUD de 4 tabelas, procedimentos, funções e triggers sobre os dados estatísticos. Somente administradores."))
# A conta de demonstracao super admin tambem ve o item, para ler o aviso de que nao cria contas (a pagina para nele).
if usuario and (usuario.pode(papeis.GERENCIAR_USUARIOS) or (usuario.demo and usuario.papel == papeis.SUPER_ADMIN)):
    administracao.append(pg("usuarios", "Usuários", "manage_accounts", "Cadastro de e-mails e papéis. Somente administradores."))

# Papeis: analista ve so o painel; admin (gerente) tambem importa dados; super_admin ve tudo, com o Modo tecnico (?tecnico=true).
modo_tecnico = bool(usuario and usuario.pode(papeis.VER_TECNICO) and st.session_state.get("tecnico", False))
grupos: dict[str, list[st.Page]] = {"Painel": principal}
if modo_tecnico:
    grupos["Técnico"] = tecnicas
if administracao:
    grupos["Administração"] = administracao

pagina = st.navigation(grupos, position="sidebar")
ui.estilo()
st.title(pagina.title, icon=pagina.icon)
ui.selo_da_fonte(ui.fonte_atual())
st.session_state["usuario"] = usuario
pagina.run()
