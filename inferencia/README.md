# Inferência Estatística no EquiDados

Validação estatística dos dados sintéticos do projeto e medição da confiabilidade dos indicadores exibidos no painel.

## 1. Objetivo

Verificar se os números do painel são confiáveis, por meio de duas conferências:

1. **Aderência dos dados sintéticos à realidade do Recife**, comparando-os com valores de referência conhecidos.
2. **Confiabilidade de cada indicador do painel**, com uma margem de erro associada a cada taxa.

## 2. Justificativa

- O painel opera sobre atendimentos sintéticos, pois os dados reais do prontuário ainda não estão disponíveis.
- Antes de qualquer conclusão, é necessário confirmar que esses dados reproduzem proporções conhecidas, como as do Censo 2022 e da Pesquisa Nacional de Saúde de 2019 (PNS).
- Taxas calculadas com poucos atendimentos são instáveis. Sem a conferência, uma variação aleatória pode ser interpretada como fato.

## 3. Responsáveis e usuários

| Papel | Descrição |
|---|---|
| Desenvolvimento | Grupo do projeto, na disciplina de Inferência Estatística |
| Usuários | Leitores do painel e avaliadores, como o professor, que acompanha a conferência pelo relatório |

## 4. Organização do repositório

| Local | Conteúdo |
|---|---|
| Esta pasta | Scripts do professor (sem alterações), consultas SQL executadas no banco e guias de uso |
| `src/mock_service` | Gerador de dados e conferência executável, utilizados também pelo painel e pelo MLflow |
| Painel | Páginas **Estatística**, **Validação** e **Conciliação**, que exibem os resultados |

## 5. Execução

A conferência é executada sempre que uma hipótese é alterada ou os dados são gerados novamente, e o resultado é exibido imediatamente. Quando o dado real estiver disponível, as mesmas medidas serão aplicadas para avaliar sua confiabilidade. O custo de execução é nulo: o processo roda localmente ou no painel.

## 6. Metodologia

- **Hipóteses:** concentradas em um único arquivo, cada uma com fonte e valor (por exemplo, o percentual de pessoas pretas ou pardas por distrito, do Censo 2022, e a proporção de pessoas lésbicas, gays e bissexuais, da PNS 2019).
- **Comparação com a referência:** por categoria (teste z e intervalo de Wilson) e por variável (qui-quadrado de aderência).
- **Tolerância prática:** em amostras grandes, diferenças mínimas tornam-se estatisticamente significativas. Por isso, a decisão considera a diferença em pontos percentuais em conjunto com o p-valor.
- **Margem de erro:** toda taxa é exibida com intervalo de confiança de 95%. Grupos com menos de 30 atendimentos são sinalizados como "n insuficiente" e excluídos de qualquer conclusão.
- **Conciliação:** cada número do relatório do professor é comparado ao valor obtido diretamente das fontes oficiais.
- **Proteção de dados:** na API, contagens abaixo de 10 são ocultadas.

## 7. Resultados

| Verificação | Resultado |
|---|---|
| Testes por categoria (teste z) | 26 realizados. 1 fora da tolerância (deficiência auditiva, p-valor próximo de 0,04), compatível com o esperado ao acaso (cerca de 1 rejeição em 26 testes a 5%) |
| Testes globais (qui-quadrado) | 4 realizados. Nenhuma rejeição |
| Conciliação com o relatório do professor | 40 números: 24 coincidentes, 2 diferenças conhecidas, 8 decorrentes de método, 4 provenientes de publicações e 2 em aberto |

**Conclusão:** os dados sintéticos reproduzem as referências adotadas.

## 8. Limitações

- Os dados continuam sendo sintéticos e **não devem ser apresentados como estatística do Recife**.
- A PNS refere-se a adultos (18 anos ou mais), enquanto a base sintética aplica as proporções a pessoas com 10 anos ou mais, conforme a regra da Secretaria.

## 9. Documentação complementar

- [`GUIA_TECNICO.md`](GUIA_TECNICO.md): indica qual arquivo faz o quê e como executar.
- [`PARA_O_PROFESSOR.md`](PARA_O_PROFESSOR.md): apresenta a comparação número a número com o relatório.
