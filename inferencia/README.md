# Inferência estatística no EquiDados

Esta parte do projeto existe para responder uma pergunta: dá para confiar nos números que o painel mostra? Vamos explicar como ela funciona seguindo sete perguntas: o quê, por quê, quem, onde, quando, como e quanto.

## O quê

Na prática, são duas conferências. Primeiro, checamos se os dados sintéticos se parecem com o Recife de verdade. Depois, mostramos, para cada número do painel, o quanto ele merece ser levado a sério.

## Por quê

Ainda não temos os dados reais do prontuário, então o painel funciona com atendimentos criados por computador. Antes de tirar qualquer conclusão desses dados, precisamos saber se eles conversam com o que já se conhece, como as proporções do Censo 2022 e da Pesquisa Nacional de Saúde de 2019 (PNS). E existe outro problema: mesmo com dados bons, uma taxa calculada com poucos atendimentos muda muito de um sorteio para outro. Sem essa conferência, dá para acabar tratando como fato um número que foi só sorte.

## Quem

Quem usa são as pessoas que leem o painel e quem avalia o trabalho, como o professor, que acompanha tudo pelo relatório dele. Quem construiu foi o grupo do projeto, na disciplina de Inferência Estatística.

## Onde

Nesta pasta você encontra os scripts do professor, exatamente como ele entregou, as consultas SQL que rodam no banco e os guias de uso. O gerador de dados e a conferência que roda de verdade ficam em `src/mock_service`, porque o painel e o MLflow dependem desse código. O resultado aparece no painel, nas páginas Estatística, Validação e Conciliação.

## Quando

A conferência roda toda vez que alguém muda uma hipótese ou gera os dados de novo, e o resultado aparece na hora. Quando o dado real chegar, as mesmas medidas vão servir para dizer o quanto dá para confiar nele.

## Como

Todas as hipóteses ficam em um único arquivo, cada uma com a sua fonte e o seu valor, como o percentual de pessoas pretas ou pardas por distrito (Censo 2022) e a proporção de pessoas lésbicas, gays e bissexuais (PNS 2019). Se alguém muda um número, enxerga na hora se os dados continuam batendo.

Para comparar com a referência, olhamos de dois jeitos: categoria por categoria, com o teste z e o intervalo de Wilson, e variável por variável, com o qui-quadrado. Só que a nossa amostra é grande, e numa amostra grande até uma diferença minúscula parece significativa. Por isso não paramos no p-valor. Olhamos também quantos pontos percentuais separam o dado da referência e combinamos uma tolerância prática, que é a diferença que aceitamos sem achar que há algo errado.

Cada taxa mostrada no painel vem com a sua margem de erro, um intervalo de confiança de 95%. Se o grupo tem menos de 30 atendimentos, a tela escreve "n insuficiente" e esse número não entra em nenhuma conclusão.

Também comparamos os nossos resultados com o relatório do professor, número por número, lado a lado com o que conseguimos direto das fontes oficiais.

No fim, dos 26 testes por categoria, só um ficou fora da tolerância: a deficiência auditiva, com p-valor perto de 0,04. Isso não preocupa, porque, rodando 26 testes a 5%, é normal que uma rejeição apareça por acaso. Os 4 testes globais não rejeitam nada. Então os dados reproduzem as referências, mas continuam sendo sintéticos, e nenhum número deles pode ser apresentado como estatística do Recife. Há ainda um detalhe: a PNS fala de adultos (18 anos ou mais), e a base sintética aplica essas proporções a quem tem 10 anos ou mais, como pede a regra da Secretaria.

## Quanto

Em números:

- 26 testes por categoria e 4 globais.
- 40 números do relatório do professor na conciliação: 24 batem, 2 são diferenças que já conhecemos, 8 se explicam pelo método, 4 vêm de publicações e 2 ainda estão em aberto.
- Taxas com menos de 30 atendimentos ficam marcadas na tela, e contagens abaixo de 10 são escondidas na API.
- O custo é zero: tudo roda no próprio computador ou no painel.

## Para quem quer ver o código

O `GUIA_TECNICO.md` explica qual arquivo faz o quê e como rodar. O `PARA_O_PROFESSOR.md` traz a comparação número a número com o relatório.
