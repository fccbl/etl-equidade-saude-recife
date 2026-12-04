"""Apresentacao 1: a solucao e o cliente (o que o EquiDados entrega, para quem e como se usa). ~10 min.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_01_solucao [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from docs.apresentacao.gerador.base import CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck, lines

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "01_Solucao_Cliente.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("A solução e o cliente", "O que o EquiDados entrega à Secretaria de Saúde do Recife, para quem e como se usa",
       "Banco de Dados · Machine Learning I · Projeto 3 · CESAR School",
       "Apresentação 1 de 5 (10 min). Aqui o foco é o produto e o cliente. Estatística, ML, banco e publicação têm apresentação própria.")

# 2 ---------------------------------------------------------------- problema
s = d.novo("O problema: o cadastro não mostra quem é atendido",
           "A política de equidade (população negra, pessoas com deficiência, LGBTQIAPN+) depende de o profissional perguntar e registrar no PEC. Campo em branco = população invisível. A pergunta do projeto: onde o cadastro falha e quais equipes precisam de apoio antes que falhe. Não tínhamos dados reais do PEC.")
for i, (a, b) in enumerate([("Raça/cor", "Base para a política de saúde da população negra"),
                            ("Deficiência", "Identifica quem precisa de acessibilidade"),
                            ("Orientação sexual e identidade de gênero", "Perguntados só a partir de 10 anos")]):
    y = 1.7 + i * 1.3
    d.box(s, 0.7, y, 6.4, 1.1, MIST)
    d.badge(s, 0.95, y + 0.28, i + 1)
    d.text(s, 1.75, y + 0.12, 5.2, 0.45, a, size=18, bold=True, color=DARK)
    d.text(s, 1.75, y + 0.58, 5.2, 0.45, b, size=14)
d.box(s, 7.6, 1.7, 5.0, 3.7, DARK)
d.text(s, 7.95, 1.95, 4.3, 0.4, "A pergunta do projeto", size=14, bold=True, color=GOLD)
d.text(s, 7.95, 2.5, 4.3, 2.0, "Onde o cadastro falha, e quais equipes precisam de apoio antes que a falha aconteça?", size=24, font="Cambria", color=WHITE)
d.text(s, 7.95, 4.75, 4.3, 0.5, "Priorizar equipes, nunca avaliar pessoas.", size=14, color=MIST, italic=True)
d.text(s, 0.7, 5.8, 11.9, 0.8, "Sem dados reais do PEC, trabalhamos com dados públicos (CNES, Censo 2022, Dados Recife) e uma base de dados estatísticos calibrada com eles.", size=15, color=GREY)

# 3 ---------------------------------------------------------------- solucao
s = d.novo("A solução: do dado ao painel e à previsão",
           "Fontes públicas e o mock entram por ETL em um Postgres (Neon). App, site e API leem o mesmo contrato de views. O ML grava previsões no banco e rastreia experimentos no MLflow. GitHub Actions testa, Render publica.")
caixas = [("Fontes", "CNES, IBGE (Censo 2022), Dados Recife, base de dados estatísticos e, no futuro, o PEC"),
          ("Banco (Neon)", "Postgres com 3 esquemas (api, mock, pec), views, funções e triggers"),
          ("Aplicação", "Painel com login Google, mapas, estatística e consultas"),
          ("Machine Learning", "Risco e KPI justo, rastreados no MLflow, exibidos na tela Risco")]
for i, (a, b) in enumerate(caixas):
    x = 0.7 + i * 3.1
    d.box(s, x, 1.8, 2.8, 2.7, MIST)
    d.badge(s, x + 0.2, 2.0, i + 1, CORAL if i == 3 else TEAL)
    d.text(s, x + 0.2, 2.75, 2.4, 0.45, a, size=18, bold=True, color=DARK)
    d.text(s, x + 0.2, 3.25, 2.4, 1.2, b, size=13)
    if i < 3:
        d.seta(s, x + 2.85, 3.0, 0.2, 0.3)
for i, (a, b) in enumerate([("GitHub Actions", "testes automáticos a cada mudança"), ("Render", "painel, API, site e MLflow no ar"), ("Docker", "ML inteiro com um comando")]):
    x = 0.7 + i * 4.05
    d.box(s, x, 4.95, 3.85, 1.3, DARK)
    d.text(s, x + 0.25, 5.1, 3.4, 0.4, a, size=18, bold=True, color=GOLD)
    d.text(s, x + 0.25, 5.55, 3.4, 0.5, b, size=14, color=WHITE)

# 4 ---------------------------------------------------------------- fontes
s = d.novo("Três fontes de dados, sempre identificadas na tela",
           "O seletor Fonte de dados fica na barra lateral. O selo no topo avisa quando o dado é sintético. Nada do mock deve ser lido como estatística do Recife.")
for i, (a, b, c, col) in enumerate([("Pública", "CNES, IBGE e Dados Recife", "Território e linha de base reais. Sem atendimentos.", TEAL),
                                    ("Dados estatísticos", "Dados sintéticos", "54 mil atendimentos gerados, calibrados com PNS 2019 e Censo 2022. Alimentam estatística e ML.", GOLD),
                                    ("PEC", "Dado real", "Importado pelo administrador em lotes validados. Ainda sem lote: é o próximo passo.", SAGE)]):
    x = 0.7 + i * 4.05
    d.box(s, x, 1.7, 3.85, 3.9, MIST)
    d.box(s, x + 0.3, 2.0, 0.7, 0.7, col, MSO_SHAPE.OVAL)
    d.text(s, x + 0.3, 2.9, 3.3, 0.5, a, size=24, bold=True, font="Cambria", color=DARK)
    d.text(s, x + 0.3, 3.45, 3.3, 0.4, b, size=15, bold=True, color=GREY)
    d.text(s, x + 0.3, 3.95, 3.3, 1.6, c, size=15)
d.text(s, 0.7, 6.0, 11.9, 0.5, "Aviso “Dados SINTÉTICOS” em todas as telas com dados estatísticos.", size=16, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 5 ---------------------------------------------------------------- papeis
s = d.novo("Quem usa e o que cada pessoa vê",
           "Login com conta Google. Três papéis. Analista: só as 5 telas. Admin: importa dados do PEC. Super admin: usuários, gestão de dados estatísticos e Modo técnico. A permissão é conferida na tela e de novo no servidor e no banco.")
cab = ["", "Analista", "Admin", "Super admin"]
linhas_tab = [("Painel (5 telas)", "✓", "✓", "✓"), ("Importar dados do PEC", "", "✓", "✓"),
              ("Modo técnico (estatística, consultas, validação)", "", "", "✓"), ("Gestão de dados estatísticos", "", "", "✓"),
              ("Gerenciar usuários", "", "", "✓")]
x0, y0, wl, wc, h = 0.7, 1.8, 5.9, 1.9, 0.62
for j, c in enumerate(cab):
    if j:
        d.box(s, x0 + wl + (j - 1) * wc, y0, wc - 0.06, h, [TEAL, SAGE, CORAL][j - 1])
        d.text(s, x0 + wl + (j - 1) * wc, y0, wc - 0.06, h, c, size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
for i, (nome, *marcas) in enumerate(linhas_tab):
    y = y0 + (i + 1) * (h + 0.08)
    d.box(s, x0, y, wl - 0.06, h, MIST)
    d.text(s, x0 + 0.25, y, wl - 0.5, h, nome, size=15, color=INK, anchor=MSO_ANCHOR.MIDDLE)
    for j, m in enumerate(marcas):
        d.box(s, x0 + wl + j * wc, y, wc - 0.06, h, MIST)
        d.text(s, x0 + wl + j * wc, y, wc - 0.06, h, m, size=22, bold=True, color=SAGE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
d.text(s, 0.7, 6.3, 11.9, 0.5, "Alterações de papel ficam registradas (quem mudou, de quê para quê, quando).", size=15, color=GREY, italic=True, align=PP_ALIGN.CENTER)

# 6 ---------------------------------------------------------------- telas 1 e 2
s = d.novo("O painel (1/3): visão geral e equidade",
           "Visão geral: KPIs e preenchimento por distrito com barras. Equidade e qualidade: taxa de pergunta de raça/cor, deficiência, orientação e gênero por distrito e mês, com intervalos de confiança e a raça/cor comparada ao Censo 2022. Cada tela diz o que mostra e como ler.")
d.tela(s, "visao_geral.png", 0.7, 1.7, 5.9, "Visão geral: preenchimento por distrito")
d.tela(s, "equidade.png", 6.9, 1.7, 5.9, "Equidade e qualidade: por distrito e mês")
d.text(s, 0.7, 5.95, 12.1, 0.8, "Barra mais cheia = melhor preenchimento. Comparar distritos pela taxa, não pela contagem. Taxas com poucos atendimentos são marcadas como instáveis.", size=14, color=GREY, align=PP_ALIGN.CENTER)

# 7 ---------------------------------------------------------------- telas 3 e 4
s = d.novo("O painel (2/3): mapas e equipes",
           "Mapas: por distrito sanitário com indicador à escolha, e por unidade de saúde colorida pela faixa de preenchimento. Equipes: ranking das equipes ESF com menor preenchimento, para priorizar apoio e capacitação.")
d.tela(s, "mapas.png", 0.7, 1.7, 5.9, "Mapas: distritos e unidades de saúde")
d.tela(s, "equipes.png", 6.9, 1.7, 5.9, "Equipes: onde apoiar primeiro")
d.text(s, 0.7, 5.95, 12.1, 0.8, "Faixas de preenchimento: Baixa (< 50%), Moderada (< 80%) e Alta (80% ou mais). As mesmas faixas valem no mapa, nas equipes e no modelo.", size=14, color=GREY, align=PP_ALIGN.CENTER)

# 8 ---------------------------------------------------------------- risco
s = d.novo("O painel (3/3): risco de baixo preenchimento",
           "A tela lê a última execução de ML gravada no banco; nada é treinado na tela. O texto da própria tela diz que é demonstração com dados estatísticos e que o modelo praticamente empata com a média histórica. Execução 24, de 28/11/2026: 83 de 415 equipes em risco alto para 2026-09, AUC 0,96, controle negativo 0,51.")
d.tela(s, "risco.png", 0.7, 1.7, 7.0)
d.text(s, 8.2, 1.7, 4.5, 4.6, lines(["Previsão do mês seguinte: 83 de 415 equipes em risco alto (set/2026).",
                                     "AUC 0,96, mas o modelo praticamente empata com a média histórica da equipe. A tela diz isso.",
                                     "Controle negativo (0,51): sem desigualdade entre equipes, o modelo não acerta. O pipeline não vaza informação.",
                                     "Serve para priorizar apoio, não para avaliar profissionais."]), size=15, bullets=True, space=12)

# 9 ---------------------------------------------------------------- importar e modo tecnico
s = d.novo("Como o dado real entra e onde fica o lado técnico",
           "O administrador envia o arquivo do PEC; o sistema valida (formato, campos, regras) e só publica o que passou. O Modo técnico é um interruptor na barra lateral, visível só ao super admin, que libera estatística, assistente, consultas e validação, sem mudar o menu do cliente.")
for i, (a, b) in enumerate([("Enviar", "Admin envia o arquivo exportado do PEC (modelo CSV documentado)."),
                            ("Validar", "Formato, campos e regras são conferidos; erros apontam linha e campo."),
                            ("Publicar", "O lote aprovado entra na fonte PEC e o painel passa a refletir.")]):
    x = 0.7 + i * 4.15
    d.cartao(s, x, 1.8, 3.7, 2.5, a, b, num=i + 1, cor=TEAL if i < 2 else SAGE, tam_corpo=14)
    if i < 2:
        d.seta(s, x + 3.75, 2.9)
d.box(s, 0.7, 4.7, 11.9, 1.75, DARK)
d.text(s, 1.1, 4.9, 11.1, 0.4, "Modo técnico (só super admin)", size=16, bold=True, color=GOLD)
d.text(s, 1.1, 5.35, 11.1, 1.0, "Metodologia · Estatística · Assistente · Consultas · Consultas avançadas · Validação · Conciliação. O cliente não vê nada disso no menu.", size=16, color=WHITE)

# 10 --------------------------------------------------------------- limites e proximos passos
s = d.novo("Limites e próximos passos",
           "Ser claro sobre o que é demonstração. O principal próximo passo é receber um lote real do PEC e refazer a previsão com ele.")
d.box(s, 0.7, 1.7, 5.8, 4.4, MIST)
d.text(s, 1.0, 1.9, 5.2, 0.4, "Limites de hoje", size=18, bold=True, color=CORAL)
d.text(s, 1.0, 2.5, 5.2, 3.5, lines(["Dados estatísticos: não é estatística do Recife.",
                                     "O modelo de risco é demonstração: praticamente empata com a média histórica.",
                                     "Poucos atendimentos por equipe e mês (8 a 25).",
                                     "Plano gratuito do Render: o serviço dorme e leva cerca de 1 minuto para acordar."]), size=15, bullets=True, space=10)
d.box(s, 6.8, 1.7, 5.8, 4.4, DARK)
d.text(s, 7.1, 1.9, 5.2, 0.4, "Próximos passos", size=18, bold=True, color=GOLD)
d.text(s, 7.1, 2.5, 5.2, 3.5, lines(["Primeiro lote do PEC pelo fluxo de importação.",
                                     "Refazer a previsão com dado real.",
                                     "Definir administradores e analistas e a rotina de atualização.",
                                     "Incluir deficiência como contexto da equipe (hoje fora do modelo)."]), size=15, color=WHITE, bullets=True, space=10)

d.fechar(SAIDA)
