# Roteiro 03: Machine Learning e MLflow (≈ 10 min, 10 slides)

Público: professora. Dois modelos: classificador de risco e KPI justo. Tudo sobre dados estatísticos: demonstra a técnica, não é achado sobre o Recife.

## Slide 1: Capa (0:30)
"Vamos prever equipes com baixo preenchimento, medir com honestidade e rastrear tudo no MLflow. São dois modelos: o classificador de risco e o KPI justo."

## Slide 2: O problema de ML (1:30)
"É uma classificação binária por equipe e mês. Com o que se sabe até o mês t, quais equipes terão índice abaixo de 50% em t+1? A unidade é equipe × mês: 415 equipes, painel de 2.905 linhas. O uso é priorizar apoio, nunca avaliar pessoas. As variáveis vêm só do passado: índice atual, médias históricas, volume, proporção de ACS, idosos e crianças, e distrito. O mês previsto nunca entra, e há teste automático contra vazamento."

## Slide 3: Validação (2:45)
"Treino de março a junho, 1.660 linhas; teste em julho e agosto, 830. A prevalência do alvo é 25,5% no treino e 19,4% no teste. Validação cruzada com janela expansível e 3 dobras, sem embaralhar no tempo.
Métricas: AUC e PR-AUC para ordenação; recall e precisão no top 20%, que corresponde à capacidade de apoio (83 equipes); Brier e calibração para ver se as probabilidades fazem sentido. E três baselines: prevalência, persistência e média histórica."

## Slide 4: Seis modelos (3:45)
"Regressão logística, árvore, KNN, Random Forest, AdaBoost e gradient boosting. Em validação cruzada temporal: logística 0,964 ± 0,003, Random Forest 0,961, AdaBoost 0,957, gradient boosting 0,954, KNN 0,936 e árvore 0,806. Com busca de hiperparâmetros, todos chegam a 0,956–0,965: na prática, empatados."

## Slide 5: O resultado honesto (4:45)
"No teste de julho e agosto: média histórica da equipe 0,966, regressão logística 0,964, persistência 0,943 e sem informação 0,500. O modelo ganha só cerca de 0,02 sobre a persistência e não supera a média histórica. Escolhemos a logística por simplicidade e interpretabilidade, antes de olhar o teste. No mock a desigualdade entre equipes é persistente por construção, então o histórico basta. É um achado, não um fracasso: com o PEC real o resultado pode ser outro."

## Slide 6: Calibração e controle negativo (5:30)
"Calibração boa nas pontas e otimista no meio: previsto 26% contra observado 18%. Para ranquear não é crítico; para usar a probabilidade como valor absoluto, recalibraríamos. No top 20% (83 equipes): recall 0,80 e precisão 0,78, Brier 0,061.
Controle negativo: o mesmo pipeline num cenário sem desigualdade entre equipes dá AUC média 0,51. Ou seja, o pipeline não vaza informação."

## Slide 7: KPI justo (6:45)
"Equipes atendem públicos diferentes. O KPI mede quanto a equipe está acima ou abaixo do esperado para o seu contexto. Passos: regressão do índice em ACS, idosos, crianças, volume e mês; resíduo ponderado pelos atendimentos; encolhimento empírico-Bayes, que puxa para zero as equipes com poucos atendimentos; e intervalo de confiança de 95%. No mock o contexto explica pouco: o ranking quase não muda (Spearman 0,999), com 153 equipes abaixo e 180 acima do esperado. A validade preditiva é igual à da média bruta (0,9664). Mais justo conceitualmente, mas não prevê melhor."

## Slide 8: Como o MLflow guarda (8:00)
"No MLflow, um **experimento** agrupa runs; cada **run** guarda parâmetros, métricas e o modelo treinado; o **Model Registry** versiona modelos com nomes estáveis. Temos 5 experimentos: validação cruzada, busca, holdout, KPI justo e o de risco de baixo preenchimento, que é o da tela. E 3 modelos no registro: equidados-risco-melhor, -logit e -hgb. O 'melhor' vem da validação cruzada."

## Slide 9: Como o MLflow se integra (9:15)
"O fluxo é: treinar com `python -m ml.executar`; rastrear no MLflow; gravar a execução e as previsões no Postgres, junto com o run id; e mostrar na tela Risco. A tela lê o Postgres, então não depende do servidor MLflow em produção e nada é treinado ao abrir a tela. A conferência das 7 métricas no MLflow, por REST, fica na página técnica Rastreio no MLflow. No Render, a imagem treina na construção, sem banco. O limite: carregar o modelo de fora ainda exige proxy de artefatos."

## Slide 10: Limites e uso responsável (10:00)
"Não dá para afirmar que o modelo funciona no Recife real, que o ML supera um método simples, nem que o KPI justo escolhe melhor, e nenhuma conclusão sobre pessoas, com 8 a 25 atendimentos por equipe e mês. Uso responsável: priorizar apoio, nunca punir. A lição de Obermeyer e colegas, 2019, é que a definição do alvo decide quem é beneficiado. Próximos passos: refazer com o PEC e comparar com a média histórica."

## Perguntas prováveis
- **Por que AUC tão alto?** Porque o histórico prevê muito (r = 0,87 entre meses); a média histórica já faz 0,966.
- **Por que escolher a logística?** Simplicidade, interpretabilidade, e foi escolhida antes de ver o teste.
- **Onde está o modelo servido?** Não é servido; as previsões são gravadas em lote no Postgres.
- **Como sabe que não há vazamento?** Variáveis só do passado, teste automático e controle negativo (AUC 0,51).
