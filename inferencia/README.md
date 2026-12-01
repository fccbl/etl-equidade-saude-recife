# Inferência estatística no EquiDados

## O contexto e o problema

Sem o dado real do prontuário, o painel roda sobre atendimentos sintéticos. Isso levanta duas perguntas que precisam de resposta antes de qualquer conclusão. A primeira é se esses dados se parecem com o Recife de verdade, ou seja, se reproduzem as proporções do Censo 2022 e da PNS 2019. A segunda é, para cada número que o painel mostra, quanto dele podemos confiar, já que uma taxa calculada com poucos atendimentos balança muito.

## A abordagem

Para a primeira pergunta, geramos os dados a partir de um único arquivo de parâmetros, onde cada hipótese tem fonte e valor, e depois comparamos o resultado com as referências. A comparação é feita categoria por categoria com teste z e intervalo de Wilson, e variável por variável com qui-quadrado de aderência. Como a amostra é grande, qualquer diferença minúscula parece significativa, então olhamos a diferença em pontos percentuais junto com o p-valor e adotamos uma tolerância prática.

Para a segunda pergunta, toda taxa mostrada leva intervalo de confiança de 95%. Quando o grupo tem menos de 30 atendimentos, a taxa aparece marcada como "n insuficiente" e não entra em conclusão nenhuma.

## O ponto central

Dos 26 testes por categoria, um ficou fora da tolerância (deficiência auditiva, p-valor perto de 0,04). Isso é o esperado: com 26 testes a 5%, cerca de 1,3 rejeição acontece só por acaso. Os quatro testes globais não rejeitam. Ou seja, os dados reproduzem as referências, mas só isso: continuam sendo sintéticos e nenhum número deles pode ser apresentado como estatística do Recife.

## A nossa solução

O gerador, os parâmetros e a validação ficam juntos e se reproduzem com um comando, então quem mudar uma hipótese vê na hora se os dados ainda batem. A página Validação do painel mostra os testes, a página Estatística traz média, mediana, desvio padrão, distribuições e correlações das equipes, e a página Conciliação confronta 40 números do relatório do professor com os obtidos direto dos órgãos oficiais. As consultas avançadas de banco de dados (anti join, full outer join e subconsultas) também fazem parte desta área.

## Onde está cada coisa

Nesta pasta ficam os scripts do professor em `validacao` (cópia fiel, sem alteração), as consultas SQL que rodam no Neon em `sql`, o guia técnico e o resumo para o professor. O gerador de dados e a validação executável continuam em `src/mock_service`, porque o painel e o MLflow importam esse código. O guia técnico, [GUIA_TECNICO.md](GUIA_TECNICO.md), diz qual arquivo faz o quê e como rodar.
