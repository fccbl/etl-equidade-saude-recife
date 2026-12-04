"""Apresentacao 5: a solucao no Render, a API e a integracao com as demais ferramentas. ~10 min.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_05_render [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from docs.apresentacao.gerador.base import CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck, lines

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "05_Render_API_Aplicacao.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("Render, API e aplicação", "Como a solução vai ao ar e como as ferramentas conversam entre si",
       "Apresentação 5 de 5 · Banco de Dados · CESAR School",
       "Apresentação 5 de 5 (10 min). Mostra onde cada peça roda, como a API se integra e como o código chega ao ar.")

# 2 ---------------------------------------------------------------- servicos
s = d.novo("Os serviços da solução no Render",
           "Quatro serviços no Render, definidos em render.yaml: o app Streamlit, a API, o site estático e o servidor MLflow. Os três primeiros falam com o Neon; o site fala só com a API. O GitHub dispara os deploys.")
serv = [("equidados-app", "Streamlit · Docker", "Painel do cliente, com login Google e as 5 telas.", TEAL),
        ("equidados-api", "FastAPI · Docker", "API de leitura /v1 e importação de lotes.", CORAL),
        ("equidados-web", "Site estático", "Tela web que lê só a API.", SAGE),
        ("equidados-mlflow", "MLflow · Docker", "Experimentos e modelos (demonstração).", GOLD)]
for i, (a, t, b, cor) in enumerate(serv):
    x = 0.7 + i * 3.05
    d.box(s, x, 1.7, 2.85, 2.7, MIST)
    d.box(s, x, 1.7, 2.85, 0.16, cor, MSO_SHAPE.RECTANGLE)
    d.text(s, x + 0.2, 2.05, 2.5, 0.4, a, size=16, bold=True, color=DARK, font="Consolas")
    d.text(s, x + 0.2, 2.5, 2.5, 0.35, t, size=13, bold=True, color=GREY)
    d.text(s, x + 0.2, 3.0, 2.5, 1.3, b, size=14)
d.box(s, 0.7, 4.75, 8.7, 1.45, DARK)
d.text(s, 1.0, 4.95, 8.1, 0.4, "Neon (Postgres)", size=18, bold=True, color=GOLD)
d.text(s, 1.0, 5.4, 8.1, 0.7, "App, API e ML leem e escrevem aqui, cada um com o seu login. O site não toca no banco.", size=14, color=WHITE)
d.box(s, 9.7, 4.75, 2.9, 1.45, TEAL)
d.text(s, 9.95, 4.95, 2.4, 0.4, "GitHub", size=18, bold=True, color=WHITE)
d.text(s, 9.95, 5.4, 2.4, 0.7, "Testes e deploy a cada merge no main.", size=14, color=WHITE)

# 3 ---------------------------------------------------------------- app
s = d.novo("A aplicação Streamlit no Render",
           "Imagem Docker com python 3.13 slim, sem rodar como root, com health check do Streamlit. Na partida, um script gera os segredos do Streamlit a partir das variáveis do Render; o app lê só do Neon, com login de leitura e, para importar, login de importador. EQUIDADOS_AMBIENTE=producao liga o login Google.")
d.lista(s, 0.7, 1.7, 5.8, 4.7, "Como roda", ["Docker: python 3.13 slim, usuário sem privilégios.", "Health check em /_stcore/health.", "Porta vem da variável PORT do Render.",
                                           "Na partida, um script monta os segredos a partir do ambiente."], TEAL, tam=14)
d.lista(s, 6.8, 1.7, 5.8, 4.7, "O que é configurado no painel do Render", ["Conexões do Neon: leitura e importador.", "Login Google: client id, client secret e endereço de retorno.",
                                                                            "Segredo do cookie: gerado pelo Render.", "Nada disso vai para o repositório."], CORAL, tam=14)

# 4 ---------------------------------------------------------------- login
s = d.novo("Login e papéis na entrada",
           "O usuário entra com a conta Google. O app lê o e-mail do token e consulta app.usuario_papel: só quem estiver na tabela entra, e o papel (analista, admin ou super admin) decide o menu. Importar dados e gerenciar usuários são conferidos de novo no servidor e no banco.")
d.fluxo(s, 1.8, [("Entrar", "O usuário clica em entrar com a conta Google."), ("Google (OIDC)", "Devolve a identidade verificada, com o e-mail."),
                 ("Tabela de papéis", "O app procura o e-mail em app.usuario_papel. Fora da tabela, não entra."), ("Menu certo", "O papel define o que aparece: painel, importar ou área técnica.")],
        h=2.7, escuro_ultimo=True, tam=14)
d.text(s, 0.7, 4.9, 11.9, 1.4, lines(["Sem senha própria para guardar: a identidade é a conta Google.", "O que a tela esconde, o servidor e o banco conferem de novo.",
                                      "Alterações de papel ficam no log de usuários."]), size=15, bullets=True, space=8)

# 5 ---------------------------------------------------------------- api
s = d.novo("A API /v1: leitura e importação",
           "API FastAPI. O acesso é por chave no cabeçalho X-API-Key; só /v1/saude é aberto. As chaves são criadas por linha de comando e têm escopo: leitura ou importar. O escopo importar exige o e-mail do administrador em nome de quem importa. CORS libera apenas o endereço do site.")
d.lista(s, 0.7, 1.7, 5.8, 3.4, "Leitura (escopo leitura)", ["/v1/fontes, /v1/territorio, /v1/resumo", "/v1/distritos e /v1/equipes", "/v1/risco e /v1/atualizacoes",
                                                         "/v1/saude: aberto, para o health check"], TEAL, tam=14)
d.lista(s, 6.8, 1.7, 5.8, 3.4, "Importação (escopo importar)", ["/v1/lotes: listar e criar lote", "publicar, reverter e descartar um lote", "Em nome de um administrador identificado"], CORAL, tam=14)
d.box(s, 0.7, 5.4, 11.9, 1.1, DARK)
d.text(s, 1.0, 5.55, 11.3, 0.9, "Chave no cabeçalho X-API-Key, com dois escopos. Para o cliente consumir os dados sem abrir o painel.", size=17, font="Cambria", color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

# 6 ---------------------------------------------------------------- web
s = d.novo("O site do cliente lê só a API",
           "Site estático (HTML, CSS e JS puros) com layout do Figma. Não tem acesso ao banco. A chave de leitura vai para um config.js gerado no build do Render a partir de uma variável de ambiente, então não fica no repositório.")
d.fluxo(s, 1.8, [("Navegador", "Abre o site estático no Render."), ("Site (JS)", "Chama a API com a chave de leitura (X-API-Key)."),
                 ("API /v1", "Confere a chave e consulta as views."), ("Neon", "Devolve resumo, distritos, equipes e risco.")], h=2.6, escuro_ultimo=True, tam=14)
d.lista(s, 0.7, 4.7, 5.8, 1.8, "Segurança", ["config.js é gerado no build; a chave não vai ao git.", "CORS libera só o endereço do site."], TEAL, tam=13)
d.lista(s, 6.8, 4.7, 5.8, 1.8, "Páginas", ["Visão geral, completude por distrito, equipes e risco."], SAGE, tam=13)

# 7 ---------------------------------------------------------------- integracao
s = d.novo("Como tudo se integra em torno do banco",
           "Os dados entram por ETL e importação; o app, a API e o ML leem views; o ML grava a execução e as previsões em tabelas do esquema app; a página Risco lê essa execução e confere as métricas no MLflow do Render pela API REST.")
d.fluxo(s, 1.7, [("Dados entram", "ETL das fontes públicas, dados estatísticos e importação do PEC."), ("Banco", "Esquemas api, mock e pec com o mesmo contrato de views."),
                 ("ML grava", "Execução e previsões vão para tabelas do esquema app."), ("Telas leem", "Risco lê o banco e confere as métricas no MLflow.")], h=2.6, tam=14)
d.lista(s, 0.7, 4.6, 5.8, 1.9, "Quem acessa o banco", ["App e API: login de leitura, e de importador só para importar.", "Treino de ML: grava a execução."], TEAL, tam=13)
d.lista(s, 6.8, 4.6, 5.8, 1.9, "O MLflow é consultado, não é dependência", ["Se o MLflow estiver dormindo, a tela avisa e oferece tentar de novo."], CORAL, tam=13)

# 8 ---------------------------------------------------------------- mlflow
s = d.novo("O MLflow no Render",
           "A imagem do MLflow treina na construção, com os dados de ml/data e as equipes do CNES guardadas no repositório (sem banco e sem segredos). Cada deploy refaz os experimentos do zero. Serve só leitura de demonstração. Limite: carregar o modelo de fora exige proxy de artefatos, ainda não feito.")
d.fluxo(s, 1.7, [("Construir a imagem", "Treina com ml/data e as equipes do CNES do repositório."), ("Registrar", "Grava os experimentos e o Model Registry."),
                 ("Servir", "Interface web e API REST, somente leitura."), ("Consultar", "A página Rastreio no MLflow confere 7 métricas por REST e abre o run.")], h=2.6, tam=14)
d.lista(s, 0.7, 4.6, 5.8, 1.9, "Por que assim", ["Sem banco e sem segredo dentro da imagem.", "Reprodutível: construir de novo refaz tudo."], TEAL, tam=13)
d.lista(s, 6.8, 4.6, 5.8, 1.9, "Limite conhecido", ["Carregar o modelo de fora do servidor ainda não funciona (proxy de artefatos)."], CORAL, tam=13)

# 9 ---------------------------------------------------------------- cicd
s = d.novo("Do commit ao ar: testes e deploy",
           "A cada push roda o workflow Testes: migra o banco de teste e roda a suíte (mais de 390 testes). Só com CI verde fazemos o merge no main; o Render reconstrói os serviços sozinho em 3 a 5 minutos. Há outros dois workflows: atualizar fontes públicas (todo dia 5) e conferir a frescura dos dados (semanal).")
d.fluxo(s, 1.7, [("Push", "Alteração em uma branch."), ("Testes", "GitHub Actions: migra o banco de teste e roda mais de 390 testes."),
                 ("Merge no main", "Só com CI verde e com a nossa autorização."), ("Deploy", "O Render reconstrói os serviços em 3 a 5 minutos.")], h=2.6, escuro_ultimo=True, tam=14)
d.lista(s, 0.7, 4.6, 5.8, 1.9, "Rotinas agendadas", ["Atualizar fontes públicas: dia 5 de cada mês.", "Frescor dos dados: toda semana."], TEAL, tam=13)
d.lista(s, 6.8, 4.6, 5.8, 1.9, "Cuidado", ["Os testes de banco rodam um por vez, na branch de testes do Neon."], CORAL, tam=13)

# 10 --------------------------------------------------------------- plano gratuito e local
s = d.novo("Plano gratuito: o que muda e como lidamos",
           "No plano gratuito do Render o serviço dorme após alguns minutos e leva cerca de 1 minuto para acordar; o MLflow também. Para o MLflow, a página Rastreio no MLflow espera até 75 segundos, mostra um spinner e tem o botão Tentar de novo; falhas não são guardadas em cache. Localmente, o docker compose sobe MLflow, dashboard de ML e notebooks.")
d.lista(s, 0.7, 1.7, 5.8, 4.7, "O que muda", ["O serviço dorme após alguns minutos sem acesso.", "O primeiro acesso leva cerca de 1 minuto.", "O MLflow também dorme: o cruzamento da tela Risco pode demorar."], CORAL, tam=14)
d.lista(s, 6.8, 1.7, 5.8, 4.7, "Como lidamos", ["Spinner e espera de até 75 s para o MLflow.", "Botão Tentar de novo; falha não fica em cache.", "Localmente: docker compose sobe MLflow, dashboard de ML e notebooks."], TEAL, tam=14)

d.fechar(SAIDA)
