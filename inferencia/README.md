# Inferência estatística no EquiDados

Este texto explica a parte de estatística do projeto em sete perguntas: o quê, por quê, quem, onde, quando, como e quanto.

## O quê

É a parte que responde: **podemos confiar nos números que o painel mostra?** Ela faz duas conferências. A primeira checa se os dados sintéticos se parecem com o Recife de verdade. A segunda mostra, para cada número do painel, quanta confiança ele merece.

## Por quê

Sem o dado real do prontuário, o painel roda sobre atendimentos criados por computador. Antes de tirar qualquer conclusão, é preciso saber se esses dados reproduzem a realidade conhecida, isto é, as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html). E, mesmo com dados bons, uma taxa calculada com poucos atendimentos balança muito. Sem essa conferência, alguém poderia tomar como fato um número que é só sorte.

## Quem

- **Quem usa:** quem lê os números do painel e quem avalia o trabalho, como o professor, que acompanha a conferência com o relatório dele.
- **Quem construiu:** o grupo do projeto, na disciplina de Inferência Estatística.

## Onde

Nesta pasta ficam os scripts do professor (cópia fiel, sem alteração), as consultas SQL que rodam no banco e os guias. O gerador de dados e a conferência executável ficam em `src/mock_service`, porque o painel e o MLflow usam esse código. No painel, as páginas **Estatística**, **Validação** e **Conciliação** mostram o resultado.

## Quando

A conferência roda sempre que alguém muda uma hipótese ou gera os dados de novo: o resultado aparece na hora. Quando o dado real chegar, as mesmas medidas passam a mostrar quanto confiar nele.

## Como

1. **Um único arquivo guarda todas as hipóteses.** Cada uma tem fonte e valor, como o percentual de pessoas pretas ou pardas por distrito (Censo 2022) e a proporção de pessoas lésbicas, gays e bissexuais (PNS 2019). Assim, quem mudar um número vê na hora se os dados ainda batem.
2. **Comparamos os dados gerados com a referência**, categoria por categoria (teste z e intervalo de Wilson) e variável por variável (qui-quadrado). Como a amostra é grande, qualquer diferença minúscula parece significativa. Por isso olhamos a diferença em pontos percentuais junto com o p-valor e adotamos uma tolerância prática.
3. **Todo número leva a sua margem de erro.** Cada taxa mostrada tem intervalo de confiança de 95%. Quando o grupo tem menos de 30 atendimentos, a taxa aparece como "n insuficiente" e não entra em conclusão nenhuma.
4. **Conciliamos com o relatório do professor**, colocando cada número dele ao lado do que obtivemos direto dos órgãos oficiais.

O resultado: dos 26 testes por categoria, **um** ficou fora da tolerância (deficiência auditiva, p-valor perto de 0,04). Era esperado, porque com 26 testes a 5% já se espera cerca de 1 rejeição por acaso. Os 4 testes globais não rejeitam. Ou seja, os dados reproduzem as referências, **mas só isso**: continuam sendo sintéticos e nenhum número deles pode ser apresentado como estatística do Recife. Um cuidado extra: a PNS fala de adultos (18 anos ou mais), e a base sintética aplica as proporções a quem tem 10 anos ou mais, como manda a regra da Secretaria.

## Quanto

- **Testes:** 26 por categoria, mais 4 globais.
- **Conciliação:** 40 números do relatório do professor. 24 batem, 2 são diferenças conhecidas, 8 são de método, 4 vêm de publicações e 2 continuam em aberto.
- **Limites de segurança:** taxas com menos de 30 atendimentos são marcadas na tela, e contagens abaixo de 10 são ocultadas na API.
- **Custo:** zero. A conferência roda no próprio computador ou no painel.

## Para quem quer ver o código

O [GUIA_TECNICO.md](GUIA_TECNICO.md) diz qual arquivo faz o quê e como rodar. O [PARA_O_PROFESSOR.md](PARA_O_PROFESSOR.md) traz a comparação número a número com o relatório.
