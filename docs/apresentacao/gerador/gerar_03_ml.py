"""Apresentacao 3: a solucao na parte de Machine Learning, como o MLflow guarda e se integra. ~10 min.
Numeros de ml/data/resultados e ml/docs/ML_GUIA_PROFESSOR.md.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_03_ml [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from docs.apresentacao.gerador.base import CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck, lines

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "03_ML_MLflow.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("Machine Learning e MLflow", "Prever equipes com baixo preenchimento, medir com honestidade e rastrear tudo no MLflow",
       "Apresentação 3 de 5 · Machine Learning I · CESAR School",
       "Apresentação 3 de 5 (10 min). Dois modelos: o classificador de risco e o KPI justo. Tudo sobre dados estatísticos: demonstra a técnica, não é achado sobre o Recife.")

# 2 ---------------------------------------------------------------- problema
s = d.novo("O problema de ML: prever o mês seguinte",
           "Classificação binária por equipe e mês. O alvo é o índice composto de t+1 (média das taxas de pergunta de raça/cor, deficiência, orientação e gênero) abaixo de 0,50, a faixa Baixa de fn_classificar_completude. Serve para priorizar apoio a equipes, não para avaliar pessoas.")
d.fluxo(s, 1.8, [("Pergunta", "Com o que se sabe até o mês t, quais equipes terão índice < 50% em t+1?"), ("Unidade", "Equipe × mês: 415 equipes ESF, painel de 2.905 linhas."),
                 ("Alvo", "1 se o índice composto do mês seguinte < 0,50 (faixa Baixa)."), ("Uso", "Priorizar apoio e capacitação, nunca avaliar pessoas.")],
        h=2.8, escuro_ultimo=True, tam=14)
d.text(s, 0.7, 5.0, 11.9, 1.4, lines(["Variáveis só do passado: índice atual, médias históricas, volume, proporção de ACS, idosos e crianças, distrito.",
                                      "O mês previsto nunca entra nas variáveis (há teste automático contra vazamento)."]), size=15, bullets=True, space=10)

# 3 ---------------------------------------------------------------- dados e validacao
s = d.novo("Dados e validação: respeitar o tempo",
           "Treino em março a junho (1.660 linhas) e teste em julho e agosto (830). Prevalência do alvo: 25,5% no treino e 19,4% no teste. A validação é temporal: nunca embaralha meses. CV com janela expansível e 3 dobras. Métricas: AUC, PR-AUC, recall e precisão no top 20% (capacidade de apoio), Brier e calibração. Baselines: prevalência, persistência e média histórica.")
d.lista(s, 0.7, 1.7, 5.8, 4.7, "Divisão temporal", ["Treino: mar a jun/2026 (1.660 linhas).", "Teste: jul e ago/2026 (830 linhas).", "Alvo positivo: 25,5% no treino e 19,4% no teste.",
                                                 "Validação cruzada com janela expansível, 3 dobras.", "Nunca embaralhar no tempo."], TEAL, tam=14)
d.lista(s, 6.8, 1.7, 5.8, 4.7, "Como medimos", ["AUC e PR-AUC: ordenação dos riscos.", "Recall e precisão no top 20%: a capacidade de apoio (83 equipes).", "Brier e calibração: as probabilidades fazem sentido?",
                                              "Baselines: prevalência, persistência e média histórica."], CORAL, tam=14)

# 4 ---------------------------------------------------------------- modelos
s = d.novo("Seis modelos e busca de hiperparâmetros",
           "Seis modelos: regressão logística, árvore de decisão, KNN, Random Forest, AdaBoost e gradient boosting. Em validação cruzada temporal, a logística fica com 0,964 ± 0,003; Random Forest 0,961; AdaBoost 0,957; gradient boosting 0,954; KNN 0,936; árvore 0,806. A busca de hiperparâmetros (grid ou aleatória) os aproxima: 0,956 a 0,965.")
d.figura(s, "mod_cv_busca.png", 0.7, 1.75, 6.4, "AUC em validação cruzada temporal, padrão e com busca", max_h=3.7)
d.lista(s, 7.5, 1.7, 5.1, 4.6, "O que a validação mostra", ["Logística: 0,964 ± 0,003 (padrão).", "Random Forest 0,961; AdaBoost 0,957; gradient boosting 0,954.",
                                                         "KNN 0,936 e árvore 0,806 ficam atrás.", "Com busca, todos chegam a 0,956 a 0,965: estão empatados."], TEAL, tam=14)

# 5 ---------------------------------------------------------------- holdout
s = d.novo("O resultado honesto: ninguém bate a média histórica",
           "No holdout de julho e agosto: média histórica da própria equipe AUC 0,966; logística 0,964; persistência 0,943. O modelo ganha só ~0,02 sobre a persistência e não supera a média histórica. Escolhemos a logística por simplicidade e interpretabilidade, antes de olhar o teste. No mock a desigualdade entre equipes é persistente por construção, então o histórico basta.")
d.figura(s, "mod_holdout.png", 0.7, 1.75, 6.6, "Desempenho no teste (jul e ago/2026)", max_h=3.6)
d.box(s, 7.7, 1.7, 4.9, 4.7, DARK)
d.text(s, 8.0, 1.9, 4.3, 0.4, "AUC no teste", size=18, bold=True, color=GOLD)
for i, (a, b) in enumerate([("Média histórica da equipe", "0,966"), ("Regressão logística", "0,964"), ("Persistência (último mês)", "0,943"), ("Sem informação (prevalência)", "0,500")]):
    y = 2.55 + i * 0.85
    d.text(s, 8.0, y, 3.0, 0.7, a, size=14, color=MIST)
    d.text(s, 11.0, y, 1.3, 0.7, b, size=22, bold=True, color=WHITE, align=PP_ALIGN.RIGHT, font="Cambria")
d.text(s, 8.0, 5.85, 4.3, 0.5, "Achado, não fracasso: com o PEC real o resultado pode ser outro.", size=12, color=MIST, italic=True)

# 6 ---------------------------------------------------------------- calibracao e controle
s = d.novo("Calibração e controle negativo",
           "Calibração: bom nas pontas e otimista nas faixas médias (previsto 26% contra observado 18% na faixa 4). Para ranquear não é crítico; para usar a probabilidade como valor absoluto, recalibrar. Controle negativo: o mesmo pipeline em um cenário sem desigualdade persistente entre equipes dá AUC média 0,51: o pipeline não vaza informação.")
d.figura(s, "mod_calibracao.png", 0.7, 1.75, 7.2, "Probabilidade prevista contra frequência observada", max_h=3.2)
d.lista(s, 8.3, 1.7, 4.3, 2.5, "Calibração", ["Boa nas pontas.", "Otimista no meio: previsto 26% contra observado 18%."], TEAL, tam=13)
d.lista(s, 8.3, 4.35, 4.3, 2.05, "Controle negativo", ["Sem desigualdade entre equipes: AUC média 0,51.", "O pipeline não vaza informação."], CORAL, tam=13)
d.text(s, 0.7, 5.4, 7.2, 1.0, lines(["Top 20% (83 equipes): recall 0,80 e precisão 0,78.", "Brier 0,061."]), size=14, bullets=True, space=6)

# 7 ---------------------------------------------------------------- kpi
s = d.novo("KPI justo: comparar equipes pelo contexto",
           "Equipes atendem públicos diferentes (mais ACS, idosos, crianças, volume). O KPI mede quanto a equipe está acima ou abaixo do esperado para o seu contexto: regressão do índice em variáveis de contexto, resíduo ponderado, encolhimento empírico-Bayes para equipes com poucos atendimentos e intervalo de confiança. No mock o contexto explica pouco: o ranking quase não muda (Spearman 0,999) e a validade preditiva é a mesma da média bruta.")
d.fluxo(s, 1.7, [("Esperado", "Regressão do índice em ACS, idosos, crianças, volume e mês."), ("Resíduo", "Observado menos esperado, ponderado pelos atendimentos."),
                 ("Encolhimento", "Poucos atendimentos puxam o resíduo para zero."), ("KPI com IC", "Acima ou abaixo do esperado, com intervalo de confiança de 95%.")], h=2.4, tam=13)
d.lista(s, 0.7, 4.35, 5.8, 2.1, "No mock", ["Contexto explica pouco: ranking quase igual (Spearman 0,999).", "153 equipes abaixo e 180 acima do esperado."], TEAL, tam=13)
d.lista(s, 6.8, 4.35, 5.8, 2.1, "Validade preditiva (AUC)", ["KPI ajustado 0,9664 e média bruta 0,9664.", "Mais justo conceitualmente, não prevê melhor."], CORAL, tam=13)

# 8 ---------------------------------------------------------------- mlflow guarda
s = d.novo("Como o MLflow guarda os experimentos",
           "O MLflow tem experimentos, que agrupam runs; cada run guarda parâmetros, métricas e artefatos (o modelo). O Model Registry versiona modelos com nomes estáveis. Aqui: equidados-ml-1-validacao-cruzada, -2-busca-hiperparametros, -3-avaliacao-holdout, -4-kpi-justo e equidados-risco-baixo-preenchimento; modelos equidados-risco-melhor, -logit e -hgb.")
d.fluxo(s, 1.7, [("Experimento", "Agrupa runs de um mesmo assunto, ex.: validação cruzada."), ("Run", "Guarda parâmetros, métricas e o modelo treinado."),
                 ("Model Registry", "Versiona os modelos com nomes estáveis."), ("Escolhido", "equidados-risco-melhor é o da validação cruzada.")], h=2.4, escuro_ultimo=True, tam=13)
d.lista(s, 0.7, 4.35, 5.8, 2.1, "5 experimentos", ["1 validação cruzada, 2 busca, 3 holdout, 4 KPI justo.", "5 risco de baixo preenchimento (o da tela)."], TEAL, tam=13)
d.lista(s, 6.8, 4.35, 5.8, 2.1, "3 modelos no registro", ["equidados-risco-melhor, -logit e -hgb."], SAGE, tam=13)

# 9 ---------------------------------------------------------------- mlflow integra
s = d.novo("Como o MLflow se integra à solução",
           "O treino (python -m ml.executar) roda o pipeline, registra no MLflow e grava a execução e as previsões no Postgres (app.ml_execucao e app.ml_predicao_equipe), guardando o mlflow_run_id. A página Risco só lê o Postgres: nada é treinado na tela. Ela confere sete métricas com o run do MLflow do Render por API REST e oferece os links. O servidor do Render treina na construção da imagem (sem banco), então é refeito a cada deploy. Limite: carregar o modelo de fora exige proxy de artefatos.")
d.fluxo(s, 1.7, [("Treinar", "ml.executar roda o pipeline e a avaliação."), ("Rastrear", "Registra experimentos e modelos no MLflow."),
                 ("Gravar", "Execução e previsões vão para o Postgres, com o run id."), ("Mostrar", "A tela Risco lê o banco; a página Rastreio no MLflow confere 7 métricas.")], h=2.5, tam=13)
d.lista(s, 0.7, 4.4, 5.8, 2.05, "Por que o app lê o Postgres", ["Não depende do servidor MLflow em produção.", "Nada é treinado ao abrir a tela."], TEAL, tam=13)
d.lista(s, 6.8, 4.4, 5.8, 2.05, "No Render", ["Imagem treina na construção, sem banco.", "Limite: carregar o modelo de fora (proxy de artefatos)."], CORAL, tam=13)

# 10 --------------------------------------------------------------- limites
s = d.novo("Limites e uso responsável",
           "O que NÃO dá para afirmar: que o modelo funciona no Recife real; que o ML supera um método simples; que o KPI justo identifica equipes melhor que o bruto. Uso responsável: priorizar apoio a equipes, nunca avaliar ou punir profissionais; a lição de Obermeyer et al. 2019 é que a definição do alvo e do proxy decide quem é beneficiado.")
d.lista(s, 0.7, 1.7, 5.8, 4.7, "O que não dá para afirmar", ["Que o modelo funciona no Recife real: os dados são sintéticos.", "Que o ML supera um método simples: a média histórica ganha.",
                                                          "Que o KPI justo escolhe melhor as equipes: a validade é igual à da média bruta.", "Nenhuma conclusão sobre pessoas: 8 a 25 atendimentos por equipe e mês."], CORAL, tam=14)
d.lista(s, 6.8, 1.7, 5.8, 4.7, "Uso responsável e próximos passos", ["Priorizar apoio a equipes, nunca punir profissionais.", "A definição do alvo decide quem é beneficiado (Obermeyer et al., 2019).",
                                                                   "Refazer com o PEC real e comparar com a média histórica.", "Incluir deficiência como contexto da equipe."], TEAL, tam=14)

d.fechar(SAIDA)
