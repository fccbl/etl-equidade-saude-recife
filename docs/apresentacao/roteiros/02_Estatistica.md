# Roteiro 02: A parte estatística (≈ 10 min, 10 slides)

Público: professora. Três perguntas: como está o preenchimento, quão confiável é cada número, o dado simulado se parece com as referências?

## Slide 1: Capa (0:30)
"A estatística responde a três perguntas: como está o preenchimento, quão confiável é cada número, e se o dado simulado se parece com as referências."

## Slide 2: Pergunta e unidade de análise (1:30)
"A unidade é a equipe de Saúde da Família: 415 equipes em 8 distritos. O indicador é a taxa de pergunta: dos atendimentos, quantos tiveram o campo perguntado, Sim ou Não. O índice composto é a média das taxas de raça/cor, deficiência, orientação e gênero, e as faixas são Baixa (< 50%), Moderada (< 80%) e Alta.
Base: 54.406 atendimentos simulados de 1º de janeiro a 28 de agosto de 2026, em média 16,4 por equipe e mês, de 8 a 25. Orientação e gênero só contam quem tem 10 anos ou mais."

## Slide 3: Posição e dispersão (2:30)
"O índice da equipe-mês tem média 0,62, mediana 0,63 e desvio padrão 0,17, indo de 0,10 a 1,00. 24,3% das equipes-mês estão na faixa Baixa. Por campo: raça/cor 74,5% e deficiência 76,3%, mas orientação 47,6% e gênero 47,8%, que são os que puxam o índice para baixo. No app: média, mediana, moda, variância, desvio padrão amostral (n − 1) e coeficiente de variação."

## Slide 4: Distribuição por distrito (3:30)
"As médias por distrito vão de 0,53 (distrito 06) a 0,68 (distrito 07), mas dentro de cada distrito a dispersão é grande e as caixas se sobrepõem. Um KPI por distrito esconde o que acontece por equipe. Conclusão prática: priorizar por equipe, não por distrito."

## Slide 5: Tipo de profissional (4:30)
"Os ACS fazem 60,2% dos atendimentos e perguntam menos em todos os campos. Raça/cor: 68,5% contra 82,8% do enfermeiro e 85,2% do médico. Orientação: 39,7% contra 58,3% e 61,6%. Uma equipe com mais ACS tende a ter índice menor sem que isso seja desempenho pior. É isso que justifica o ajuste de contexto no KPI justo."

## Slide 6: Correlação (5:30)
"A correlação de Pearson entre o índice de um mês e o do seguinte é 0,87: quem preenche mal continua preenchendo mal. O histórico é um previsor muito forte, e por isso qualquer modelo precisa ser comparado com baselines de persistência e média histórica. Volume e proporção de idosos quase não se correlacionam com o alvo no nível da equipe. E lembrar: correlação não é causa."

## Slide 7: Tendência mensal (6:15)
"O índice médio sobe de 59,3% em fevereiro para 65,5% em agosto, e a parcela de equipes na faixa Baixa cai de 29,2% para 19,0%. Consequência metodológica: a validação não pode misturar meses ao acaso, tem de respeitar o tempo, treinando no passado e testando no futuro."

## Slide 8: Incerteza (7:30)
"Nenhuma taxa vai sozinha. Contamos k atendimentos com o campo perguntado de n no total, a taxa é k/n, e juntamos o intervalo de confiança de Wilson a 95%. Wilson porque funciona com amostras pequenas e com taxas perto de 0% ou 100%, onde o intervalo normal falha. Abaixo de 30 atendimentos a taxa é marcada como 'n insuficiente' e fica cinza nos mapas."

## Slide 9: Validar o dado simulado (9:00)
"O dado é sintético, calibrado com Censo 2022 e PNS 2019. Para saber se reproduz as proporções de referência: teste z por categoria com intervalo de Wilson e tolerância, e qui-quadrado de aderência por variável. Resultado: 26 testes, 1 fora da tolerância (Deficiência, Auditiva, p ≈ 0,04). Como 26 testes a 5% rejeitam cerca de 1,3 por sorte, é o esperado. Os 4 testes globais de qui-quadrado não rejeitam. A referência de deficiência respeita a idade, usando o Censo por faixa etária."

## Slide 10: No app e limites (10:00)
"No Modo técnico: Estatística com sete análises, Validação com os testes, Conciliação com cada número do relatório ao lado do obtido dos órgãos. Limites: dado sintético, 8 a 25 atendimentos por equipe e mês, só sete meses de painel e correlação não é causalidade."

## Perguntas prováveis
- **Por que Wilson e não o intervalo normal?** Amostras pequenas e taxas extremas.
- **Por que n = 30 como corte?** Convenção prática para marcar instabilidade; é regra de leitura, não teste formal.
- **Por que 1 teste fora não invalida?** 26 testes a 5%: espera-se ~1,3 por acaso.
- **Deficiência fora do modelo, por quê?** Cresce com a idade (2,8% a 29,7%); fica como trabalho futuro, contexto da equipe.
