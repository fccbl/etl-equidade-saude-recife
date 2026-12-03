# Machine Learning no EquiDados

Este texto explica a parte de aprendizado de máquina do projeto em sete perguntas: o quê, por quê, quem, onde, quando, como e quanto.

## O quê

É um modelo que olha o histórico de cada equipe de Saúde da Família e tenta adivinhar quais delas vão **preencher pouco** a raça/cor, a deficiência, a orientação sexual e a identidade de gênero no mês seguinte. Mais exatamente, quais terão o índice de preenchimento abaixo de 50%. O resultado aparece na tela **Risco** do painel, como uma lista de equipes para priorizar.

Também faz parte desta área o **KPI justo**, um indicador que ajusta o índice de cada equipe pelo contexto em que ela trabalha, como a proporção de agentes comunitários, para não penalizar uma equipe só pela situação em que atua.

## Por quê

A Secretaria de Saúde do Recife tem 415 equipes. Capacitar todas de uma vez não cabe no orçamento nem no tempo, então é preciso saber por onde começar. Em vez de esperar o problema aparecer, o modelo avisa com um mês de antecedência quais equipes estão caminhando para ele.

## Quem

- **Quem usa:** quem planeja capacitações na Secretaria. A unidade analisada é sempre a equipe. Nunca avaliamos pessoas nem profissionais.
- **Quem construiu:** o grupo do projeto, na disciplina de Machine Learning.

## Onde

Tudo mora nesta pasta: o código do modelo, o dashboard que roda sem banco de dados, os cadernos de análise (notebooks), os dados e os resultados. A tela Risco do painel apenas **lê** o último resultado gravado no banco. Ela nunca treina nada ao ser aberta. Os experimentos ficam registrados no MLflow, uma ferramenta que guarda cada teste feito, para qualquer pessoa conferir como chegamos aos números.

## Quando

O modelo prevê o **mês seguinte** ao último dado disponível. O treino é manual: roda-se de novo quando entra dado novo, e o resultado fica gravado até a próxima vez. Quando o dado real do prontuário chegar, o mesmo processo passa a rodar sobre ele.

## Como

1. **Organizamos a pergunta.** Montamos uma tabela com uma linha por equipe e por mês. As características usam só o passado, e a resposta é o que aconteceu no mês seguinte.
2. **Comparamos seis tipos de modelo**, com ajuste fino de cada um, para escolher o melhor.
3. **Testamos como na vida real:** treinamos com o passado e testamos com o futuro. Misturar os meses ao acaso daria uma nota falsa, porque o preenchimento melhora com o tempo.
4. **Escolhemos a regressão logística**, um modelo simples, fácil de explicar e que foi tão bom quanto os mais complexos.
5. **Registramos tudo no MLflow**, com os resultados e os modelos guardados.

O ponto que mais importa é este: **o modelo funciona, mas quase não ganha de uma regra simples.** A regressão logística tem nota 0,964 (numa escala em que 1 é perfeito). A regra "a equipe continua como foi em média até aqui" tem 0,966. Isso acontece porque o índice de um mês explica quase tudo do mês seguinte. Como teste de sanidade, geramos dados em que a equipe não influencia nada, e a nota do modelo caiu para 0,51, ou seja, ele não inventa padrão onde não existe. Dizemos isso abertamente, inclusive na tela Risco, porque o que importa para a Secretaria não é a nota, e sim a lista de equipes para priorizar.

## Quanto

- **Dados:** 415 equipes e cerca de 54 mil atendimentos sintéticos, que viram uma tabela de equipe por mês. Os atendimentos seguem as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html), por exemplo a proporção de pessoas lésbicas, gays e bissexuais, que o Censo não traz.
- **Modelos:** 6 comparados, 5 experimentos e 3 modelos guardados no MLflow.
- **Tempo:** a comparação completa leva cerca de 1 minuto.
- **Custo:** zero. Tudo roda em planos gratuitos, e quem só quer avaliar o trabalho nem precisa de banco de dados, porque os dados de ML estão versionados junto do código.
- **Limite importante:** os dados são sintéticos, então o trabalho prova a técnica, mas não diz nada sobre o Recife de verdade.

## Para quem quer ver o código

Os comandos para rodar tudo e a lista arquivo por arquivo estão em [COMANDOS.md](COMANDOS.md). A tela Risco do painel está em `src/app/paginas/risco.py`.
