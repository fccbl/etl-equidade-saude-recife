# Machine Learning no EquiDados

## O contexto e o problema

A Secretaria de Saúde do Recife quer saber se as equipes de Saúde da Família estão perguntando, em cada atendimento, a raça/cor, a deficiência, a orientação sexual e a identidade de gênero das pessoas. Sem esse registro não há como medir equidade, e capacitar todas as 415 equipes de uma vez não cabe no orçamento nem no tempo. Precisamos saber por onde começar.

O dado real do prontuário (PEC) é sigiloso e ainda não chegou até nós. Por isso trabalhamos com atendimentos sintéticos, gerados com as proporções do Censo 2022 e da PNS 2019 sobre as equipes reais do CNES. Isso quer dizer que o que mostramos aqui prova a técnica, mas não diz nada sobre o Recife de verdade.

## A abordagem

Transformamos a pergunta numa previsão: com o que cada equipe fez até o mês atual, quais delas terão um índice de preenchimento abaixo de 50% no mês seguinte? Montamos uma tabela com uma linha por equipe e por mês, em que as características usam só o passado e a resposta é o mês que vem. A unidade é sempre a equipe. Nunca avaliamos pessoas nem profissionais.

Comparamos seis tipos de modelo (KNN, árvore, Random Forest, AdaBoost, regressão logística e gradient boosting), com busca de hiperparâmetros. A validação respeita o tempo: treinamos no passado e testamos no futuro, porque o preenchimento melhora ao longo dos meses e misturar os meses ao acaso daria uma nota falsa. Todos os experimentos ficam registrados no MLflow.

## O ponto central

O modelo funciona, mas quase não ganha de uma regra simples. A regressão logística, que foi a escolhida, tem AUC de 0,964. A regra "a equipe continua como foi em média até aqui" tem 0,966. Isso acontece porque o índice de um mês explica quase tudo do mês seguinte (correlação de 0,87). Como teste de sanidade, geramos dados em que a equipe não influencia nada, e o modelo caiu para 0,51, ou seja, não inventa padrão onde não existe.

Dizemos isso abertamente, inclusive na tela Risco do painel, porque o que importa para a Secretaria não é a nota do modelo, e sim a lista de equipes para priorizar.

## A nossa solução

Entregamos três coisas. A primeira é a lista de equipes com maior chance de baixo preenchimento no próximo mês, na tela Risco, que apenas lê o último resultado gravado no banco e nunca treina ao abrir. A segunda é um indicador que chamamos de KPI justo: ele ajusta o índice pelo contexto da equipe, como a proporção de agentes comunitários, para não penalizar uma equipe só pela situação em que trabalha. A terceira é o registro completo no MLflow, com os cinco experimentos e os modelos guardados, para qualquer pessoa conferir como chegamos aos números.

Tudo roda sem banco de dados para quem só quer avaliar o trabalho, porque o conjunto de dados de ML está versionado junto do código. Quando o dado real do PEC for importado, o mesmo pipeline passa a rodar sobre ele.

## Onde está cada coisa

Todo o ML está nesta pasta. Os módulos Python (painel, modelo, execução, comparação de modelos, KPI justo) ficam na raiz dela; o dashboard offline está em `dashboard`, as análises em `notebooks`, o conjunto de dados e os resultados em `data`, e os guias de apoio à avaliação em `docs`. A tela Risco do painel (`src/app/paginas/risco.py`) só lê o que este código grava. Os comandos para rodar tudo, e a lista arquivo por arquivo, estão em [COMANDOS.md](COMANDOS.md).
