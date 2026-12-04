"""Apresentacao 2: a estrutura de dados do projeto, no roteiro pedido pelo professor de Inferencia Estatistica. ~10 min.
Blocos: geracao dos dados (e a demonstracao de que seguem a metodologia), pipeline, bancos de dados, algoritmos de ML, outras solucoes.
Numeros do relatorio SBC (scripts/relatorio_sbc/conteudo.py), de params/modelo_aula09.py e de docs/projeto/VALIDACAO_LOCAL.md.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_02_estatistica [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.text import PP_ALIGN

from docs.apresentacao.gerador.base import CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck, lines

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "02_Estatistica.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("Estrutura de dados", "Do projeto: geração dos dados, pipeline, bancos, algoritmos de ML e outras soluções",
       "Apresentação 2 de 5 · Inferência Estatística · Machine Learning I · CESAR School",
       "Apresentação 2 de 5 (10 min), no roteiro pedido pelo professor: geração dos dados e demonstração de que seguem a metodologia de Inferência Estatística; pipeline; bancos de dados; algoritmos de ML; outras soluções.")

# 2 ---------------------------------------------------------------- roteiro
s = d.novo("Roteiro: cinco blocos, da origem do dado ao consumo",
           "O projeto ajuda a Secretaria a ver onde o cadastro de raça/cor, deficiência, orientação e gênero falha. Sem o PEC real, o dado é gerado a partir de resultados empíricos públicos. A apresentação segue os cinco itens pedidos pelo professor.")
d.fluxo(s, 1.8, [("Geração", "Dos resultados empíricos (PNS, Censo) ao mock, e a demonstração estatística."), ("Pipeline", "Fluxo do dado, da origem ao consumo."),
                 ("Bancos de dados", "Quais escolhemos e por quê."), ("Algoritmos", "Seis modelos e a justificativa da escolha."),
                 ("Outras soluções", "Painel, API, site, MLflow e assistente.")], h=2.9, escuro_ultimo=True, tam=14)
d.text(s, 0.7, 5.1, 11.9, 1.3, lines(["Problema: onde o cadastro de equidade em saúde falha, e quais equipes precisam de apoio.", "Os 54.406 atendimentos usados são dados estatísticos, calibrados com dados públicos: não são estatística do Recife."]),
       size=15, bullets=True, space=8)

# 3 ---------------------------------------------------------------- geracao 1: parametros
s = d.novo("Geração dos dados (1/3): dos resultados empíricos aos parâmetros",
           "Nenhuma probabilidade é escrita à mão no gerador: todas vivem em params/modelo_aula09.py, que importa os resultados empíricos (PNS 2019, Censo 2022 e Spizzirri et al. 2021). Onde a fonte não cobre, a suposição é uma hipótese nomeada, de H1 a H10, e fica visível. Os dados imitam proporções, não pessoas. A versão atual é aula09-2026.2: a deficiência passou a ser sorteada pela taxa da faixa etária do Censo.")
d.lista(s, 0.7, 1.7, 6.3, 4.75, "Fontes empíricas", ["Raça/cor: Censo 2022 do Recife (Preta, Parda, Branca, Amarela, Indígena).",
                                                    "Deficiência: Censo 2022 (SIDRA 10125), taxa por 17 faixas etárias; tipos pelo SIDRA 10127.",
                                                    "Orientação sexual: PNS 2019, com fator Recife/Brasil (2,5% de LGB no Recife).",
                                                    "Gênero: razão de sexo do Censo e Spizzirri et al. 2021 (trans 0,69%; não-binário 1,19%)."], TEAL, tam=16)
d.lista(s, 7.3, 1.7, 5.3, 4.75, "Um único lugar, com hipóteses nomeadas", ["Módulo único: params/modelo_aula09.py (versão aula09-2026.2).", "10 hipóteses nomeadas, H1 a H10.",
                                                                          "Ex.: H1 recusa de gênero = recusa de orientação (3,4%).", "Ex.: H9 proporções de adultos aplicadas a 10 anos ou mais.",
                                                                          "H10 (tipo de profissional) é premissa, sem fonte empírica.", "Teste automático: toda distribuição soma 1."], CORAL, tam=16)

# 4 ---------------------------------------------------------------- geracao 2: sorteio
s = d.novo("Geração dos dados (2/3): como o mock é sorteado",
           "O conteúdo (raça, gênero, orientação, deficiência) é sorteado com os parâmetros da aula 9. A orientação é condicionada ao perfil do gênero. O preenchimento, isto é, quem pergunta cada campo, é um modelo logístico com efeitos latentes por equipe e distrito, efeito do tipo de profissional e tendência no tempo; assim um classificador não apenas redescobre uma taxa fixa por equipe. É reprodutível: mesma semente e mesmas equipes dão o mesmo resultado. Orientação e gênero só de 10 anos ou mais.")
d.fluxo(s, 1.8, [("Território real", "415 equipes ESF do CNES, em 8 distritos."), ("Conteúdo", "Raça, gênero, orientação e deficiência sorteados com os parâmetros da aula 9."),
                 ("Preenchimento", "Modelo logístico: efeito de equipe, distrito, profissional e mês."), ("Atendimentos", "54.406, de 1º/jan a 28/ago de 2026, com semente fixa.")],
        h=2.9, escuro_ultimo=True, tam=14)
d.text(s, 0.7, 5.1, 11.9, 1.4, lines(["Por que separar conteúdo e preenchimento: o que a pessoa é (Censo, PNS) é diferente de quem pergunta (equipe e profissional).",
                                      "Reprodutível: mesma semente e mesmas equipes, mesmo resultado."]), size=15, bullets=True, space=10)

# 5 ---------------------------------------------------------------- geracao 3: demonstracao inferencia
s = d.novo("Geração dos dados (3/3): demonstração com Inferência Estatística",
           "Para provar que o dado sintético reproduz as proporções de referência usamos a metodologia da disciplina: por categoria, estimativa, intervalo de confiança de Wilson, teste z bilateral e tolerância (referência de 5% ou mais: diferença de até 1 ponto percentual; abaixo de 5%: a referência dentro do IC); por variável, qui-quadrado de aderência. Resultado: 26 testes, 1 fora da tolerância (Deficiência, Auditiva, p ≈ 0,04), o que se espera por acaso (26 testes a 5% rejeitam cerca de 1,3 por sorte); os 4 testes globais não rejeitam. Mostramos sempre a diferença em pontos percentuais junto do p-valor: com n grande, significativo não é importante.")
d.fluxo(s, 1.8, [("Referência", "Censo 2022 e PNS 2019, por categoria."), ("Por categoria", "Estimativa, IC de Wilson e teste z bilateral, com tolerância."),
                 ("Por variável", "Qui-quadrado de aderência."), ("Leitura", "Diferença em p.p. junto do p-valor.")], h=2.5, escuro_ultimo=True, tam=14)
d.lista(s, 0.7, 4.5, 5.8, 2.0, "Resultado", ["26 testes, 1 fora da tolerância (p ≈ 0,04).", "Os 4 testes globais (qui-quadrado) não rejeitam."], TEAL, tam=14)
d.lista(s, 6.8, 4.5, 5.8, 2.0, "Como ler", ["26 testes a 5% rejeitam cerca de 1,3 por sorte.", "Com n grande, significativo não é o mesmo que importante."], CORAL, tam=14)

# 6 ---------------------------------------------------------------- pipeline
s = d.novo("Pipeline: do dado de origem ao consumo",
           "As fontes públicas e o mock entram por ETL, e o PEC por importação validada, em um Postgres (Neon) com três esquemas de mesmo contrato. Views alimentam o painel, a API e o ML. O ML grava previsões no banco e rastreia experimentos no MLflow. GitHub Actions testa a cada mudança e o Render publica.")
d.fluxo(s, 1.8, [("Origem", "CNES, IBGE, Dados Recife, dados estatísticos e, no futuro, o PEC."), ("ETL", "Carga das fontes públicas e do mock; PEC em lotes validados."),
                 ("Banco (Neon)", "Esquemas api, mock e pec, com o mesmo contrato de views."), ("Consumo", "Painel, API, site e ML leem as views."),
                 ("Decisão", "Apoio e capacitação das equipes certas.")], h=2.9, escuro_ultimo=True, tam=13)
d.lista(s, 0.7, 5.0, 5.8, 1.5, "Qualidade", ["Mais de 390 testes automáticos a cada mudança (GitHub Actions)."], TEAL, tam=13)
d.lista(s, 6.8, 5.0, 5.8, 1.5, "Publicação", ["Render reconstrói painel, API, site e MLflow em 3 a 5 min."], CORAL, tam=13)

# 7 ---------------------------------------------------------------- bancos
s = d.novo("Bancos de dados: o que escolhemos e por quê",
           "Postgres porque o problema é relacional (território, equipe, pessoa, atendimento) e a disciplina pede views, funções, procedures e triggers; o SQL é escrito à mão, sem ORM. Neon porque é Postgres serverless e gratuito, com branches (cópias instantâneas a partir da produção) e logins separados por papel. Três esquemas com o mesmo contrato para as três fontes. O MLflow guarda experimentos e modelos, e o resultado oficial vai para o Postgres.")
d.lista(s, 0.7, 1.7, 5.8, 4.75, "Postgres no Neon", ["Modelo relacional: território, equipe, pessoa, atendimento.", "Views, funções, procedures e triggers; SQL escrito à mão, sem ORM.",
                                                     "Branches: cópia da produção para testar sem risco.", "Logins separados: leitura e importador.",
                                                     "Plano gratuito (limite de 10 branches)."], TEAL, tam=16)
d.lista(s, 6.8, 1.7, 5.8, 4.75, "Um contrato, três fontes", ["api: dados públicos (CNES, IBGE, Dados Recife).", "mock: dados estatísticos calibrados.", "pec: dado real, sensível, em lotes validados.",
                                                          "app: usuários, importações, execuções de ML e chaves.", "MLflow: experimentos e modelos; a tela lê o Postgres."], CORAL, tam=16)

# 8 ---------------------------------------------------------------- ML algoritmos
s = d.novo("Algoritmos de Machine Learning: seis modelos e a escolha",
           "O problema é uma classificação binária por equipe e mês: quais equipes terão índice abaixo de 50% no mês seguinte. Testamos seis modelos: regressão logística, árvore, KNN, Random Forest, AdaBoost e gradient boosting, com validação cruzada temporal (janela expansível, 3 dobras, sem embaralhar meses). A logística fica com 0,964 ± 0,003; com busca de hiperparâmetros todos chegam a 0,956–0,965. Escolhemos a logística por simplicidade e interpretabilidade, antes de olhar o teste.")
d.figura(s, "mod_cv_busca.png", 0.7, 1.75, 6.4, "AUC em validação cruzada temporal, padrão e com busca", max_h=3.7)
d.lista(s, 7.5, 1.7, 5.1, 4.75, "Por que a logística", ["Logística 0,964 ± 0,003; Random Forest 0,961; AdaBoost 0,957; gradient boosting 0,954.", "KNN 0,936 e árvore 0,806 ficam atrás.",
                                                       "Com busca, todos empatam (0,956 a 0,965).", "Escolhida por simplicidade e interpretabilidade, antes de ver o teste."], TEAL, tam=13)

# 9 ---------------------------------------------------------------- ML resultado
s = d.novo("Machine Learning: o resultado honesto, o KPI justo e o MLflow",
           "No teste de julho e agosto: média histórica da equipe AUC 0,966, logística 0,964, persistência 0,943. O modelo não supera a média histórica, porque no mock a desigualdade entre equipes é persistente por construção. O controle negativo dá AUC 0,51, então o pipeline não vaza informação. O KPI justo compara cada equipe com o esperado para o seu contexto, com intervalo de confiança; no mock o ranking quase não muda (Spearman 0,999). O MLflow guarda experimentos, runs e modelos, e a tela Risco lê o Postgres.")
d.cartao(s, 0.7, 1.75, 3.85, 3.6, "Resultado honesto", lines(["Média histórica: AUC 0,966.", "Logística: AUC 0,964.", "Persistência: AUC 0,943.", "Controle negativo: 0,51, sem vazamento."]), num=1, tam_corpo=16)
d.cartao(s, 4.75, 1.75, 3.85, 3.6, "KPI justo", lines(["Compara a equipe com o esperado para o seu contexto (ACS, idosos, crianças, volume), com IC de 95%.", "No mock o ranking quase não muda (Spearman 0,999)."]), num=2, cor=CORAL, tam_corpo=16)
d.cartao(s, 8.8, 1.75, 3.85, 3.6, "MLflow", lines(["5 experimentos e 3 modelos no registro.", "O treino grava a execução e as previsões no Postgres, com o run id; a tela Risco lê o banco."]), num=3, cor=SAGE, tam_corpo=16)

d.text(s, 0.7, 5.6, 11.9, 0.8, "Conclusão: o modelo demonstra a técnica, mas não supera um método simples nos dados estatísticos. Com o PEC real o resultado pode ser outro.", size=16, color=DARK, bold=True)

# 10 --------------------------------------------------------------- outras solucoes e limites
s = d.novo("Outras soluções e limites",
           "Além do modelo: o painel com cinco telas e Modo técnico, a API /v1 com chave e escopos, um site estático que lê só a API, o MLflow no Render, o Docker Compose para rodar o ML localmente e o assistente de perguntas, que não usa IA generativa: reconhece a pergunta por palavras-chave e roda uma consulta pronta sobre as views agregadas. Não desenvolvemos servidor MCP. Limites: dado sintético, poucas observações por equipe e mês, correlação não é causalidade.")
d.tela(s, "risco.png", 0.8, 1.9, 4.6, "Tela Risco do painel")
d.lista(s, 5.9, 1.7, 3.3, 4.75, "Soluções", ["Painel: 5 telas e Modo técnico.", "API /v1 com chave e escopos.", "Site que lê só a API.", "MLflow no Render.", "Docker Compose para o ML.",
                                          "Assistente por consultas prontas, sem IA generativa."], TEAL, tam=12)
d.lista(s, 9.4, 1.7, 3.2, 4.75, "Limites", ["Dado sintético.", "8 a 25 atendimentos por equipe e mês.", "Correlação não é causalidade.", "Sem servidor MCP."], CORAL, tam=13)

d.fechar(SAIDA)
