"""Gera EquiDados_Apresentacao.pptx. Uso: pip install python-pptx; python docs/apresentacao/gerar_pptx.py docs/apresentacao/EquiDados_Apresentacao.pptx"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

FIG = str(Path(__file__).resolve().parents[1] / "relatorio" / "figuras") + "/"
OUT = sys.argv[1]

def rgb(h): return RGBColor.from_string(h)
DARK, TEAL, CORAL, GOLD, SAGE, GREY, INK, MIST, WHITE = "0B3C49", "0F7C8C", "E4572E", "F2B544", "5B8E7D", "6B7B84", "1F2A30", "EEF4F5", "FFFFFF"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def box(s, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); sh.line.fill.background(); sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.06
    return sh


def text(s, x, y, w, h, runs, size=14, color=INK, bold=False, font="Calibri", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, bullets=False, space=6):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) and runs and isinstance(runs[0], list) else [runs if isinstance(runs, list) else [(runs, {})]]
    for i, par in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if bullets:
            p.space_after = Pt(space)
        for item in par:
            t, o = item if isinstance(item, tuple) else (item, {})
            r = p.add_run(); r.text = ("•  " if bullets and item is par[0] else "") + t
            f = r.font; f.name = o.get("font", font); f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold); f.italic = o.get("italic", italic)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def badge(s, x, y, t, fill=TEAL):
    b = box(s, x, y, 0.55, 0.55, fill, MSO_SHAPE.OVAL)
    tf = b.text_frame; tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(t); r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = rgb(WHITE); r.font.name = "Calibri"
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE


def lines(items): return [[(t, {})] for t in items]


n_slide = [0]
def novo(titulo, notas, escuro=False, capa=False):
    s = prs.slides.add_slide(BLANK)
    n_slide[0] += 1
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = rgb(DARK if (escuro or capa) else WHITE)
    if titulo:
        text(s, 0.7, 0.4, 11.9, 0.9, titulo, size=32, bold=True, font="Cambria", color=WHITE if escuro else DARK, anchor=MSO_ANCHOR.MIDDLE)
    if not capa and not escuro:
        text(s, 0.7, 7.05, 8, 0.3, "EquiDados · Equidade em saúde no Recife", size=10, color=GREY)
        text(s, 12.1, 7.05, 0.6, 0.3, str(n_slide[0]), size=10, color=GREY, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notas
    return s


# 1 capa
s = novo(None, "Abertura: o problema da Secretaria de Saúde do Recife e o que o grupo construiu (banco, aplicação, estatística e dois modelos de ML).", capa=True)
box(s, 9.8, -1.6, 5.2, 5.2, TEAL, MSO_SHAPE.OVAL); box(s, 11.0, 4.6, 3.4, 3.4, CORAL, MSO_SHAPE.OVAL)
text(s, 0.8, 1.9, 9, 1.3, "EquiDados", size=66, bold=True, font="Cambria", color=WHITE)
text(s, 0.8, 3.3, 8.6, 1.1, "Equidade em saúde no Recife: do cadastro do PEC ao apoio às equipes", size=26, color=MIST)
text(s, 0.8, 5.3, 9, 0.4, "Banco de Dados · Machine Learning I · Projeto 3 · CESAR School", size=16, color=MIST)
text(s, 0.8, 5.8, 9, 0.4, "Integrantes: COMPLETAR", size=14, color=GOLD)

# 2 problema
s = novo("O problema: o cadastro não mostra quem é atendido", "A política de equidade (população negra, pessoas com deficiência, LGBTQIAPN+) depende de o profissional perguntar e registrar. Se o campo fica em branco, a população some do dado e da política.")
for i, (a, b) in enumerate([("Raça/cor", "Base para a política de saúde da população negra"), ("Deficiência", "Identifica quem precisa de acessibilidade"),
                            ("Orientação sexual e identidade de gênero", "Só para pessoas com 10 anos ou mais")]):
    y = 1.6 + i * 1.25
    box(s, 0.7, y, 6.4, 1.05, MIST); badge(s, 0.95, y + 0.25, i + 1)
    text(s, 1.75, y + 0.1, 5.2, 0.4, a, size=18, bold=True, color=DARK); text(s, 1.75, y + 0.5, 5.2, 0.45, b, size=14)
box(s, 7.6, 1.6, 5.0, 3.55, DARK)
text(s, 7.95, 1.85, 4.3, 0.4, "A pergunta do projeto", size=14, bold=True, color=GOLD)
text(s, 7.95, 2.35, 4.3, 1.9, "Onde o cadastro falha, e quais equipes precisam de apoio antes que a falha aconteça?", size=24, font="Cambria", color=WHITE)
text(s, 7.95, 4.4, 4.3, 0.5, "Priorizar equipes, nunca avaliar pessoas.", size=14, color=MIST, italic=True)
text(s, 0.7, 5.6, 11.9, 0.9, "Não tínhamos dados reais do PEC: trabalhamos com dados públicos (CNES, Censo 2022, Dados Recife) e uma base simulada calibrada com eles.", size=15, color=GREY)

# 3 arquitetura
s = novo("A solução: do dado público ao painel e ao modelo", "Fontes públicas e o mock entram por ETL em um Postgres (Neon). Os esquemas api, mock e pec compartilham o mesmo contrato de views. App Streamlit, site e MLflow rodam no Render, com CI no GitHub Actions.")
caixas = [("Fontes", "CNES, IBGE (Censo 2022), Dados Recife, base simulada e, no futuro, o PEC real"),
          ("Banco (Neon)", "Postgres com 3 esquemas (api, mock, pec), 16 migrações, views, funções e triggers"),
          ("Aplicação", "Streamlit com login Google, mapas, estatística e consultas SQL"),
          ("Machine Learning", "Risco e KPI justo, rastreados no MLflow e exibidos na tela Risco")]
for i, (a, b) in enumerate(caixas):
    x = 0.7 + i * 3.1
    box(s, x, 1.7, 2.8, 2.7, MIST); badge(s, x + 0.2, 1.9, i + 1, CORAL if i == 3 else TEAL)
    text(s, x + 0.2, 2.65, 2.4, 0.45, a, size=18, bold=True, color=DARK); text(s, x + 0.2, 3.15, 2.4, 1.2, b, size=13)
    if i < 3:
        box(s, x + 2.85, 2.9, 0.2, 0.3, GREY, MSO_SHAPE.RIGHT_ARROW)
for i, (a, b) in enumerate([("GitHub Actions", "testes automáticos a cada mudança"), ("Render", "app, site, API e MLflow no ar"), ("Docker", "ML inteiro com um comando")]):
    x = 0.7 + i * 4.05
    box(s, x, 4.85, 3.85, 1.2, DARK); text(s, x + 0.25, 5.0, 3.4, 0.4, a, size=18, bold=True, color=GOLD); text(s, x + 0.25, 5.45, 3.4, 0.45, b, size=14, color=WHITE)

# 4 fontes
s = novo("Três fontes de dados, sempre identificadas na tela", "O seletor Fonte de dados fica na barra lateral. O selo no topo avisa quando o dado é sintético. Nada do mock deve ser lido como estatística do Recife.")
for i, (a, b, c, col) in enumerate([("Pública", "CNES, IBGE e Dados Recife", "Território e linha de base reais. Sem atendimentos.", TEAL),
                                    ("Simulação", "Dados sintéticos", "54 mil atendimentos gerados, calibrados com PNS 2019 e Censo 2022. Alimentam estatística e ML.", GOLD),
                                    ("PEC", "Dado real", "Importado pelo administrador em lotes validados. Ainda sem lote: é o próximo passo.", SAGE)]):
    x = 0.7 + i * 4.05
    box(s, x, 1.6, 3.85, 3.9, MIST); box(s, x + 0.3, 1.9, 0.7, 0.7, col, MSO_SHAPE.OVAL)
    text(s, x + 0.3, 2.8, 3.3, 0.5, a, size=24, bold=True, font="Cambria", color=DARK)
    text(s, x + 0.3, 3.35, 3.3, 0.4, b, size=15, bold=True, color=GREY); text(s, x + 0.3, 3.85, 3.3, 1.5, c, size=15)
text(s, 0.7, 5.9, 11.9, 0.6, "Cuidado central: a base simulada mostra que o pipeline funciona; ela não é um achado sobre o Recife.", size=16, bold=True, color=CORAL)

# 5 menu
s = novo("Feedback 1: menu mais enxuto, com submenus", "Antes: 15 itens soltos no topo (para administradores). Agora: 6 grupos, cada um abre uma lista. Administração só aparece para administradores; Validação só no módulo acadêmico.")
text(s, 0.7, 1.55, 3, 0.4, "Antes", size=16, bold=True, color=GREY)
antes = ["Visão geral", "Equidade e qualidade", "Mapas", "Equipes", "Consultas", "Estatística", "Consultas avançadas", "Risco", "Assistente", "Validação", "Conciliação", "Metodologia", "Importar", "Gestão de dados", "Usuários"]
for i, a in enumerate(antes):
    c, r = i % 2, i // 2
    box(s, 0.7 + c * 1.95, 2.0 + r * 0.56, 1.85, 0.46, MIST); text(s, 0.8 + c * 1.95, 2.0 + r * 0.56, 1.7, 0.46, a, size=11, color=GREY, anchor=MSO_ANCHOR.MIDDLE)
box(s, 4.75, 3.75, 0.7, 0.5, CORAL, MSO_SHAPE.RIGHT_ARROW)
text(s, 5.8, 1.55, 3, 0.4, "Agora", size=16, bold=True, color=TEAL)
for i, (a, b) in enumerate([("Início", "Visão geral · Metodologia"), ("Equidade", "Equidade e qualidade · Mapas · Equipes"), ("Análise", "Estatística · Risco (ML) · Assistente"),
                            ("Consultas SQL", "Consultas · Consultas avançadas"), ("Validação", "Validação · Conciliação"), ("Administração", "Importar dados · Gestão de dados · Usuários")]):
    y = 2.0 + i * 0.78
    box(s, 5.8, y, 6.8, 0.68, MIST); badge(s, 5.95, y + 0.065, i + 1, CORAL if i == 2 else TEAL)
    text(s, 6.7, y, 2.1, 0.68, a, size=16, bold=True, color=DARK, anchor=MSO_ANCHOR.MIDDLE); text(s, 8.75, y, 3.75, 0.68, b, size=13, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.7, 6.68, 11.9, 0.3, "15 itens soltos viraram 6 grupos; a navegação é a nativa do Streamlit (menu superior com listas).", size=13, color=GREY)

# 6 legendas
s = novo("Feedback 2: cada gráfico agora explica o que mostra", "O professor de dados achou os gráficos bons, mas faltava clareza. Todo gráfico passou a ter uma legenda padrão com três partes. Exemplo: o gráfico de taxa por profissional.")
for i, (a, b, col) in enumerate([("O que mostra", "o que está sendo medido e comparado", TEAL), ("Como ler", "o que uma barra alta, uma cor escura ou uma linha subindo significa", SAGE), ("Cuidado", "o limite da interpretação (acaso, n pequeno, não é causa)", CORAL)]):
    x = 0.7 + i * 4.05
    box(s, x, 1.55, 3.85, 1.75, MIST); box(s, x + 0.25, 1.8, 0.5, 0.5, col, MSO_SHAPE.OVAL)
    text(s, x + 0.95, 1.8, 2.7, 0.5, a, size=18, bold=True, color=DARK, anchor=MSO_ANCHOR.MIDDLE); text(s, x + 0.25, 2.45, 3.4, 0.8, b, size=14)
box(s, 0.7, 3.65, 11.9, 2.1, DARK)
text(s, 1.0, 3.8, 11.3, 0.4, "Exemplo real (Equidade e qualidade, taxa por profissional)", size=13, bold=True, color=GOLD)
text(s, 1.0, 4.25, 11.3, 1.6, [("O que mostra: ", {"bold": True, "color": GOLD}), ("em que parcela dos atendimentos cada tipo de profissional perguntou cada campo. Cada cor é um profissional; o traço fino é o intervalo de confiança de 95%.  ", {"color": WHITE}),
                              ("Como ler: ", {"bold": True, "color": GOLD}), ("barra mais alta = pergunta mais; traços que não se sobrepõem indicam diferença que provavelmente não é acaso.  ", {"color": WHITE}),
                              ("Cuidado: ", {"bold": True, "color": GOLD}), ("o objetivo é apoiar a capacitação, não avaliar pessoas.", {"color": WHITE})], size=16)
text(s, 0.7, 6.1, 11.9, 0.4, "Aplicado em Visão geral, Equidade, Mapas, Equipes, Consultas, Estatística (7 gráficos), Risco e Assistente.", size=13, color=GREY)

# 7 banco
s = novo("Banco de dados: o que foi entregue", "Etapas 01 a 06 do projeto de BD. Observação: o enunciado cita Java e proíbe ORM; o projeto é Python/Streamlit com SQLAlchemy usando SQL em texto. Esse ponto será tratado com a professora.")
for i, (a, b) in enumerate([("16", "migrações versionadas, aplicadas em ordem por esquema"), ("3", "esquemas (api, mock, pec) com o mesmo contrato de views"),
                            ("4", "consultas avançadas: anti join, full outer join e 2 subconsultas"), ("4", "tabelas com CRUD, procedimentos, funções e triggers")]):
    c, r = i % 2, i // 2
    x, y = 0.7 + c * 6.1, 1.6 + r * 2.25
    box(s, x, y, 5.8, 2.0, MIST)
    text(s, x + 0.3, y + 0.2, 1.6, 1.6, a, size=66, bold=True, font="Cambria", color=CORAL if i == 2 else TEAL, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 2.1, y + 0.2, 3.5, 1.6, b, size=16, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.7, 6.3, 11.9, 0.5, "O administrador gerencia usuários, papéis e a importação do PEC; a gestão de dados roda sobre a simulação.", size=14, color=GREY)

# 8 estatística
s = novo("Estatística descritiva: a equipe é a unidade de análise", "Cada ponto é uma equipe de Saúde da Família no período escolhido. A página tem filtros em cascata e exporta Excel.")
text(s, 0.7, 1.6, 6.6, 4.8, lines(["Média, mediana, moda, variância, desvio padrão, assimetria e CV por indicador", "Histograma, boxplot por distrito, barras com desvio padrão, rosca por faixa",
                                    "Dispersão com reta de regressão e matriz de correlação (Pearson e Spearman)", "Tendência mensal com reta e teste de significância",
                                    "Faixas Baixa < 50%, Moderada < 80%, Alta, as mesmas da função fn_classificar_completude do banco"]), size=17, bullets=True, space=10)
s.shapes.add_picture(FIG + "eda_distrito.png", Inches(7.7), Inches(1.7), width=Inches(4.9))
s.shapes.add_picture(FIG + "eda_persistencia.png", Inches(8.55), Inches(4.4), height=Inches(2.5))

# 9 dois modelos
s = novo("Dois modelos, duas perguntas", "O ML responde duas perguntas diferentes sobre as equipes. As duas usam o mesmo painel equipe x mês, 415 equipes.")
for i, (l, a, b, c, col) in enumerate([("A", "Risco de baixo preenchimento", "Com o que se sabe até o mês t, quais equipes terão índice de completude < 50% no mês t+1?", "Classificação binária, regressão logística escolhida entre 6 modelos. Alimenta a tela Risco.", CORAL),
                                       ("B", "KPI justo de completude", "Quanto cada equipe está acima ou abaixo do esperado para o seu contexto (ACS, idosos, crianças, volume)?", "Regressão de contexto, resíduo ponderado, encolhimento empírico-Bayes e IC 95%.", TEAL)]):
    x = 0.7 + i * 6.1
    box(s, x, 1.6, 5.8, 4.6, MIST); badge(s, x + 0.3, 1.9, l, col)
    text(s, x + 1.0, 1.9, 4.6, 0.55, a, size=22, bold=True, font="Cambria", color=DARK, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.3, 2.8, 5.2, 0.3, "Pergunta", size=12, bold=True, color=GREY); text(s, x + 0.3, 3.1, 5.2, 1.3, b, size=19)
    text(s, x + 0.3, 4.5, 5.2, 0.3, "Método", size=12, bold=True, color=GREY); text(s, x + 0.3, 4.8, 5.2, 1.2, c, size=17)

# 10 modelo A método
s = novo("Modelo A: como foi construído e validado", "Sem embaralhar no tempo: treino 2026-03..06 (1.660 linhas), teste 2026-07..08 (830). Prevalência de baixo preenchimento: 25,5% no treino e 19,4% no teste. Bootstrap por equipe porque linhas da mesma equipe não são independentes.")
for i, (a, b) in enumerate([("Alvo", "índice composto do mês seguinte < 0,50 (média das taxas de raça/cor, deficiência, orientação e gênero)"),
                            ("Variáveis", "só passado: índice atual, média histórica, volume, proporção de ACS, idosos e crianças, distrito"),
                            ("Validação", "temporal: treino em meses anteriores, teste em posteriores, e validação cruzada de janela expansível (3 janelas)"),
                            ("Modelos", "logística, árvore, Random Forest, AdaBoost, KNN e gradient boosting, com busca de hiperparâmetros"),
                            ("Referências", "prevalência, persistência (último mês) e média histórica da equipe: o que o ML precisa superar"),
                            ("Anti-vazamento", "teste automático: o mês previsto nunca entra; controle negativo deu AUC 0,51")]):
    c, r = i % 2, i // 2
    x, y = 0.7 + c * 6.1, 1.6 + r * 1.7
    box(s, x, y, 5.8, 1.5, MIST)
    text(s, x + 0.25, y + 0.15, 5.3, 0.4, a, size=17, bold=True, color=CORAL if i == 5 else TEAL); text(s, x + 0.25, y + 0.58, 5.3, 0.85, b, size=14)

# 11 resultado A
s = novo("Modelo A: o histórico da equipe vence os modelos", "AUC no teste. O eixo começa em 0,90 para mostrar as diferenças; elas são pequenas e os intervalos de confiança se sobrepõem (logística 0,951 a 0,976). Achado honesto: nos dados simulados a desigualdade entre equipes é persistente por construção, então o histórico basta.")
rot = ["Média histórica", "Random Forest", "AdaBoost", "Regressão logística", "KNN", "Gradient boosting", "Árvore", "Persistência"]
val = [0.966, 0.965, 0.965, 0.964, 0.962, 0.962, 0.957, 0.943]
cd = CategoryChartData(); cd.categories = rot; cd.add_series("AUC no teste", val)
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.5), Inches(8.0), Inches(5.3), cd); ch = gf.chart
ch.has_legend = False; ch.has_title = True; ch.chart_title.text_frame.text = "AUC no teste (eixo a partir de 0,90)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13); ch.chart_title.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(DARK)
ch.category_axis.reverse_order = True; ch.category_axis.tick_labels.font.size = Pt(12)
va = ch.value_axis; va.minimum_scale = 0.90; va.maximum_scale = 1.0; va.major_unit = 0.02; va.tick_labels.font.size = Pt(11); va.tick_labels.number_format = "0.00"; va.tick_labels.number_format_is_linked = False
va.major_gridlines.format.line.color.rgb = rgb("D5DEE1"); va.format.line.fill.background()
pl = ch.plots[0]; pl.gap_width = 45; pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = "0.000"; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(12)
for i, pt in enumerate(pl.series[0].points):
    pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(CORAL if i == 3 else (GREY if i == 7 else TEAL))
box(s, 8.9, 1.6, 3.7, 4.9, DARK)
text(s, 9.2, 1.8, 3.1, 0.4, "O que isso diz", size=16, bold=True, color=GOLD)
text(s, 9.2, 2.3, 3.1, 4.0, lines(["Regressão logística escolhida antes de ver o teste: simples e interpretável", "Ganho sobre a persistência: cerca de 0,02 de AUC",
                                    "Top 20% (83 equipes): recall 0,80 e precisão 0,78", "No mock, equipe ruim continua ruim: o histórico resume o sinal"]), size=14, color=WHITE, bullets=True, space=10)

# 12 modelo B
s = novo("Modelo B: KPI justo, ajustado pelo contexto da equipe", "O contexto do mock explica pouco, então o ranking quase não muda (Spearman 0,999). O valor do KPI é conceitual: ajusta, encolhe equipes com poucos atendimentos e mostra incerteza. Validade preditiva igual à da média bruta.")
for i, (a, b) in enumerate([("Contexto", "regressão do índice em ACS, idosos, crianças, volume e mês"), ("Esperado", "índice que a equipe teria dado o seu contexto"),
                            ("Resíduo", "observado menos esperado, ponderado pelos atendimentos"), ("Encolhimento", "poucos atendimentos puxam o resíduo para zero")]):
    x = 0.7 + i * 3.05
    box(s, x, 1.6, 2.85, 2.3, MIST); badge(s, x + 0.2, 1.8, i + 1)
    text(s, x + 0.2, 2.5, 2.45, 0.4, a, size=17, bold=True, color=DARK); text(s, x + 0.2, 2.95, 2.45, 0.9, b, size=13)
for i, (a, b) in enumerate([("0,999", "Spearman entre ranking bruto e ajustado"), ("153 / 180", "equipes abaixo / acima do esperado (IC 95% fora de zero)"), ("0,966", "AUC do KPI ajustado = AUC da média bruta")]):
    x = 0.7 + i * 4.05
    box(s, x, 4.3, 3.85, 1.9, DARK)
    text(s, x + 0.25, 4.4, 3.4, 0.95, a, size=40, bold=True, font="Cambria", color=GOLD, anchor=MSO_ANCHOR.MIDDLE); text(s, x + 0.25, 5.35, 3.4, 0.75, b, size=13, color=WHITE)
text(s, 0.7, 6.5, 11.9, 0.4, "Leitura honesta: mais justo conceitualmente, mas não prevê melhor que a média simples.", size=14, color=GREY)

# 13 risco ligado
s = novo("A tela Risco está ligada ao modelo de ML (validado)", "Validação feita no banco de produção (somente leitura): execução 18, 22/11/2026, modelo logit-1.0; 415 equipes; 83 em risco alto (20%). Bate com os resultados do curso. Pendência: refazer a execução depois do merge da migração 016 (dados em aula09-2026.2).")
for i, (a, b, c) in enumerate([("Treino", "python -m src.ml.executar", "regressão logística"), ("Banco", "app.ml_execucao e app.ml_predicao_equipe", "métricas, importâncias, 415 previsões"), ("Tela Risco", "dados.ml_execucao()", "lista priorizada, AUC, importâncias")]):
    x = 0.7 + i * 4.1
    box(s, x, 1.6, 3.6, 1.95, MIST)
    text(s, x + 0.25, 1.75, 3.1, 0.45, a, size=20, bold=True, font="Cambria", color=DARK); text(s, x + 0.25, 2.25, 3.1, 0.6, b, size=13, bold=True, color=TEAL); text(s, x + 0.25, 2.9, 3.1, 0.55, c, size=13)
    if i < 2:
        box(s, x + 3.68, 2.4, 0.34, 0.3, CORAL, MSO_SHAPE.RIGHT_ARROW)
text(s, 0.7, 3.95, 6, 0.4, "Conferido no banco de produção", size=16, bold=True, color=DARK)
text(s, 0.7, 4.4, 6.3, 2.4, lines(["AUC na tela 0,963 = holdout do notebook 0,964 (mesma família, parâmetro C diferente)", "Mesmas 415 equipes e mesmo mês previsto (2026-09); 79 das 83 de maior risco coincidem",
                                    "A tela avisa que o modelo empata com a média histórica: coerente com o relatório"]), size=14, bullets=True, space=8)
box(s, 7.4, 3.95, 5.2, 2.85, MIST)
text(s, 7.7, 4.1, 4.6, 0.4, "Pontos de atenção", size=16, bold=True, color=CORAL)
text(s, 7.7, 4.55, 4.6, 2.1, lines(["Execução anterior à migração 016: refazer depois do merge", "A tela lê as previsões do Postgres e confere as métricas com o run do MLflow (mesmos 7 valores)", "Só há execução para a fonte Simulação"]), size=14, bullets=True, space=8)

# 14 limites
s = novo("O que podemos e o que não podemos afirmar", "Honestidade metodológica: o resultado negativo do ML é um achado, não uma falha. O objeto de análise é a equipe, não a pessoa; por equipe e mês há só 8 a 25 atendimentos.", escuro=True)
for i, (a, col, itens) in enumerate([("Podemos afirmar", GOLD, ["O pipeline é reprodutível: dados, painel, modelos, MLflow e Docker", "A validação é temporal e sem vazamento (controle negativo 0,51)", "A tela Risco usa de fato o modelo treinado", "Cada gráfico agora traz o que mostra e como ler"]),
                                     ("Não podemos afirmar", CORAL, ["Que o modelo funciona no Recife real: os atendimentos são simulados", "Que o ML supera um método simples: a média histórica ganha", "Que o KPI justo identifica equipes melhor que o bruto", "Qualquer conclusão sobre pessoas ou causas"])]):
    x = 0.7 + i * 6.1
    box(s, x, 1.6, 5.8, 4.9, INK); text(s, x + 0.3, 1.8, 5.2, 0.5, a, size=24, bold=True, font="Cambria", color=col)
    text(s, x + 0.3, 2.5, 5.2, 3.8, lines(itens), size=18, color=WHITE, bullets=True, space=14)

# 15 próximos passos
s = novo("Próximos passos", "Dependem de dado real e de decisões com a professora. Itens de infraestrutura: a migração 016 fica bloqueada pelo banco de testes do CI.")
for i, (a, b) in enumerate([("Dado real do PEC", "Importar um lote pela página Importar dados, refazer o treino e comparar: o resultado do ML pode mudar"),
                            ("Segundo uso do ML", "Recomendar serviços por distrito a partir do perfil da população; exige dado real (no mock não varia por distrito)"),
                            ("Fechar a migração 016", "Corrigir o banco de testes do CI, mergear, regerar dataset, notebooks e relatório"),
                            ("Combinar com a professora", "Linguagem (Java) e uso de ORM no enunciado de BD; acesso ao repositório privado")]):
    y = 1.6 + i * 1.28
    box(s, 0.7, y, 11.9, 1.1, MIST); badge(s, 0.95, y + 0.27, i + 1, CORAL if i == 3 else TEAL)
    text(s, 1.8, y + 0.12, 3.6, 0.86, a, size=18, bold=True, color=DARK, anchor=MSO_ANCHOR.MIDDLE); text(s, 5.5, y + 0.12, 6.9, 0.86, b, size=14, anchor=MSO_ANCHOR.MIDDLE)

# 16 demo
s = novo("Demonstração: onde ver tudo funcionando", "Abrir o app com alguns minutos de antecedência: o plano gratuito do Render dorme quando fica parado.", escuro=True)
for i, (a, b, c) in enumerate([("Aplicação", "equidados-app.onrender.com", "login Google; dashboards, mapas, estatística, Risco"), ("Site público", "equidados-web.onrender.com", "apresentação do projeto"),
                               ("MLflow", "equidados-mlflow.onrender.com", "5 experimentos e 3 modelos registrados"), ("ML offline", "docker compose up --build", "MLflow, dashboard e notebooks locais")]):
    y = 1.6 + i * 1.2
    box(s, 0.7, y, 11.9, 1.0, INK)
    text(s, 1.0, y, 2.2, 1.0, a, size=20, bold=True, font="Cambria", color=GOLD, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.3, y, 4.6, 1.0, b, size=17, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE); text(s, 8.0, y, 4.4, 1.0, c, size=14, color=MIST, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.7, 6.55, 11.9, 0.4, "Os atendimentos exibidos são sintéticos (selo no topo de cada tela).", size=13, color=GOLD)

prs.save(OUT)
print("ok", OUT, n_slide[0])
