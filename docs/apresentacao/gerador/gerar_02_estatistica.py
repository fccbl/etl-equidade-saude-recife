"""Apresentacao 2: a solucao na parte estatistica (descritiva, incerteza e validacao do dado sintetico). ~10 min.
Numeros do relatorio SBC (scripts/relatorio_sbc/conteudo.py) e de docs/projeto/VALIDACAO_LOCAL.md.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_02_estatistica [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.text import PP_ALIGN

from docs.apresentacao.gerador.base import CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck, lines

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "02_Estatistica.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("A parte estatística", "Descrever o preenchimento, medir a incerteza e validar o dado simulado",
       "Apresentação 2 de 5 · Banco de Dados e Machine Learning I · CESAR School",
       "Apresentação 2 de 5 (10 min). A estatística responde três perguntas: como está o preenchimento, quão confiável é cada número e se o dado simulado se parece com as referências.")

# 2 ---------------------------------------------------------------- pergunta
s = d.novo("A pergunta e a unidade de análise",
           "Cada ponto das análises é uma equipe de Saúde da Família no período escolhido. O indicador é a taxa de pergunta: dos atendimentos, quantos tiveram o campo perguntado (Sim ou Não). Orientação sexual e identidade de gênero contam só pessoas com 10 anos ou mais. Tudo é calculado na hora a partir da view v_atendimentos.")
d.fluxo(s, 1.8, [("Unidade", "Equipe de Saúde da Família: 415 equipes ESF em 8 distritos."), ("Indicador", "Taxa de pergunta: o campo foi perguntado (Sim ou Não)."),
                 ("Índice composto", "Média das taxas de raça/cor, deficiência, orientação e gênero."), ("Faixas", "Baixa (< 50%), Moderada (< 80%) e Alta (80% ou mais).")], h=2.7, escuro_ultimo=True, tam=14)
d.text(s, 0.7, 4.9, 11.9, 1.5, lines(["54.406 atendimentos simulados, de 1º de janeiro a 28 de agosto de 2026.", "Em média 16,4 atendimentos por equipe e mês (de 8 a 25).",
                                      "Orientação e gênero: só 10 anos ou mais."]), size=15, bullets=True, space=8)

# 3 ---------------------------------------------------------------- posicao e dispersao
s = d.novo("Posição e dispersão: o que a equipe típica preenche",
           "O índice composto da equipe-mês tem média 0,62, desvio padrão 0,17, mediana 0,63, de 0,10 a 1,00; 24,3% das equipes-mês estão na faixa Baixa. Raça/cor (74,5%) e deficiência (76,3%) são perguntadas em cerca de três quartos dos atendimentos; orientação (47,6%) e gênero (47,8%) ficam abaixo da metade e são os que mais puxam o índice para baixo. A página Estatística traz média, mediana, moda, variância e desvio padrão amostral (n − 1) e coeficiente de variação.")
d.figura(s, "eda_campos.png", 0.7, 1.75, 6.6, "Taxa de pergunta por campo da ficha", max_h=3.4)
d.lista(s, 7.7, 1.7, 4.9, 4.7, "Índice composto da equipe-mês", ["Média 0,62 e mediana 0,63.", "Desvio padrão 0,17, de 0,10 a 1,00.", "24,3% na faixa Baixa.",
                                                            "Orientação e gênero puxam o índice para baixo."], TEAL, tam=14)
d.text(s, 0.7, 5.5, 6.6, 0.9, "Medidas no app: média, mediana, moda, variância e desvio padrão amostral (n − 1), coeficiente de variação.", size=13, color=GREY, italic=True)

# 4 ---------------------------------------------------------------- distrito
s = d.novo("Distribuição por distrito: o distrito explica pouco",
           "As médias vão de 0,53 (distrito 06) a 0,68 (distrito 07), com 05 e 07 liderando, mas a dispersão dentro de cada distrito é grande e as caixas se sobrepõem. Um KPI por distrito esconde o que acontece por equipe: a priorização deve ser na equipe. No app: boxplot por distrito e média ± desvio padrão.")
d.figura(s, "eda_distrito.png", 0.7, 1.75, 7.0, "Índice composto por distrito sanitário, ordenado pela mediana", max_h=3.8)
d.lista(s, 8.1, 1.7, 4.5, 4.7, "Leitura", ["Médias de 0,53 (distrito 06) a 0,68 (distrito 07).", "Dentro de cada distrito a dispersão é grande.", "As caixas se sobrepõem.", "Conclusão: priorizar por equipe, não por distrito."], CORAL, tam=14)

# 5 ---------------------------------------------------------------- profissional
s = d.novo("O tipo de profissional pesa bastante",
           "Os ACS fazem 60,2% dos atendimentos e perguntam menos em todos os campos: raça/cor 68,5% contra 82,8% do enfermeiro e 85,2% do médico; orientação sexual 39,7% contra 58,3% e 61,6%. Uma equipe com mais ACS tende a ter índice menor sem que isso seja desempenho pior: é o que justifica o ajuste de contexto do KPI justo.")
d.figura(s, "eda_profissional.png", 0.7, 1.75, 7.0, "Taxa de pergunta por campo e tipo de profissional", max_h=3.8)
d.lista(s, 8.1, 1.7, 4.5, 4.7, "Em números", ["ACS: 60,2% dos atendimentos.", "Raça/cor: ACS 68,5%, enfermeiro 82,8%, médico 85,2%.", "Orientação: ACS 39,7%, enfermeiro 58,3%, médico 61,6%.",
                                           "Por isso o KPI justo ajusta pelo contexto."], TEAL, tam=14)

# 6 ---------------------------------------------------------------- correlacao
s = d.novo("Correlação: o passado da equipe prevê o futuro",
           "A correlação entre o índice de um mês e o do seguinte é 0,87: equipes que preenchem mal continuam preenchendo mal. Isso torna o histórico um previsor muito forte e exige comparar qualquer modelo com baselines de persistência e média histórica. A matriz de correlação mostra também que o volume e a proporção de idosos quase não se correlacionam com o alvo no nível da equipe. No app: Pearson e Spearman, com dispersão e reta de regressão. Correlação não é causalidade.")
d.figura(s, "eda_correlacao.png", 0.7, 1.75, 4.3, "Correlação de Pearson (variáveis do painel e alvo)", max_h=4.2)
d.figura(s, "eda_persistencia.png", 5.5, 1.75, 3.9, "Índice no mês t contra t+1 (r = 0,87)", max_h=3.6)
d.lista(s, 9.8, 1.7, 2.8, 4.7, "Leitura", ["r = 0,87 entre meses.", "Histórico prevê muito.", "Correlação não é causa."], CORAL, tam=13)

# 7 ---------------------------------------------------------------- tendencia
s = d.novo("Tendência mensal: o preenchimento melhora",
           "O índice médio sobe de 59,3% em fevereiro para 65,5% em agosto e a parcela de equipes na faixa Baixa cai de 29,2% para 19,0%. Consequência metodológica direta: a validação não pode misturar meses ao acaso, deve respeitar o tempo.")
d.figura(s, "eda_evolucao.png", 0.7, 1.75, 7.2, "Índice médio (eixo esquerdo) e equipes abaixo de 50% (eixo direito)", max_h=3.8)
d.box(s, 8.3, 1.7, 4.3, 4.7, DARK)
d.text(s, 8.6, 1.9, 3.7, 0.4, "Fevereiro para agosto", size=16, bold=True, color=GOLD)
for i, (a, b) in enumerate([("Índice médio", "59,3% para 65,5%"), ("Equipes na faixa Baixa", "29,2% para 19,0%")]):
    y = 2.6 + i * 1.3
    d.text(s, 8.6, y, 3.7, 0.4, a, size=14, color=MIST)
    d.text(s, 8.6, y + 0.4, 3.7, 0.6, b, size=22, bold=True, color=WHITE, font="Cambria")
d.text(s, 8.6, 5.3, 3.7, 1.0, "Por isso a validação respeita o tempo: treino no passado, teste no futuro.", size=13, color=MIST, italic=True)

# 8 ---------------------------------------------------------------- incerteza
s = d.novo("Incerteza: nenhuma taxa vai sozinha",
           "Toda taxa vem com intervalo de confiança de Wilson, que se comporta bem com amostras pequenas e taxas perto de 0% ou 100%. Abaixo de 30 atendimentos a taxa é marcada como n insuficiente e aparece em cinza nos mapas. Comparar distritos pela taxa, não pela contagem. No app, cada tela diz o que mostra, como ler e quando o número é instável.")
d.fluxo(s, 1.8, [("Contar", "k atendimentos com o campo perguntado, de n no total."), ("Taxa", "k dividido por n, em pontos percentuais."),
                 ("Intervalo", "Intervalo de confiança de Wilson, a 95%."), ("Marcar", "n abaixo de 30: n insuficiente, em cinza no mapa.")], h=2.6, escuro_ultimo=True, tam=14)
d.lista(s, 0.7, 4.7, 5.8, 1.8, "Por que Wilson", ["Funciona com amostras pequenas.", "Funciona com taxas perto de 0% ou 100%."], TEAL, tam=13)
d.lista(s, 6.8, 4.7, 5.8, 1.8, "Regra de leitura", ["Comparar pela taxa, não pela contagem.", "Taxa com poucos atendimentos é marcada como instável."], CORAL, tam=13)

# 9 ---------------------------------------------------------------- validacao
s = d.novo("Validar o dado simulado contra as referências",
           "O dado é sintético e calibrado com Censo 2022 e PNS 2019. Para saber se reproduz as proporções de referência usamos teste z por categoria, intervalo de Wilson com tolerância e qui-quadrado de aderência por variável. Resultado: 26 testes, 1 fora da tolerância (Deficiência · Auditiva, p ≈ 0,04), o que se espera por acaso (26 testes a 5% rejeitam cerca de 1,3 por sorte); os 4 testes globais de qui-quadrado não rejeitam. A referência de deficiência respeita a idade (Censo 2022 por faixa etária).")
d.fluxo(s, 1.7, [("Referência", "Censo 2022 e PNS 2019 por categoria."), ("Teste", "Teste z e intervalo de Wilson, com tolerância."),
                 ("Global", "Qui-quadrado de aderência por variável."), ("Leitura", "26 testes: 1 fora, o esperado por acaso.")], h=2.5, escuro_ultimo=True, tam=14)
d.lista(s, 0.7, 4.4, 5.8, 2.05, "Resultado", ["26 testes, 1 fora da tolerância (p ≈ 0,04).", "Os 4 testes globais (qui-quadrado) não rejeitam."], TEAL, tam=13)
d.lista(s, 6.8, 4.4, 5.8, 2.05, "Como ler", ["26 testes a 5% rejeitam cerca de 1,3 por sorte.", "Deficiência é comparada com o Censo por faixa etária."], CORAL, tam=13)

# 10 --------------------------------------------------------------- app e limites
s = d.novo("Onde isso está no app e quais são os limites",
           "A página Estatística (Modo técnico) traz sete análises: distribuição, dispersão por distrito, média e desvio padrão, faixas de preenchimento, correlação entre duas variáveis, matriz de correlação e tendência mensal. As páginas Validação e Conciliação mostram os testes e cada número do relatório ao lado do obtido dos órgãos. Limites: dado sintético, poucas observações por equipe e correlação não é causa.")
d.lista(s, 0.7, 1.7, 5.8, 4.7, "No app (Modo técnico)", ["Estatística: 7 análises (distribuição, dispersão, média ± desvio, faixas, correlação, matriz e tendência).", "Validação: os testes contra as referências.",
                                                       "Conciliação: cada número do relatório ao lado do obtido dos órgãos."], TEAL, tam=14)
d.lista(s, 6.8, 1.7, 5.8, 4.7, "Limites", ["Dado sintético: não é estatística do Recife.", "8 a 25 atendimentos por equipe e mês: poucos.", "Correlação não é causalidade.",
                                          "7 meses de painel."], CORAL, tam=14)

d.fechar(SAIDA)
