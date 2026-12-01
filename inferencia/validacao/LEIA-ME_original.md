# Código dos cálculos — Equidade em Saúde no Recife

Código que gerou e validou os dados sintéticos do relatório
"Validação dos dados sintéticos – Projeto Equidade em Saúde no Recife".

Banco: Neon, projeto `equidade-saude-recife`, branch `ajuste-proporcoes-aula9`.
A branch `production` não foi alterada.

## Arquivos, na ordem de uso

| Arquivo | O que faz | Onde roda | Seção do relatório |
|---|---|---|---|
| `01_ajuste_proporcoes.sql` | Sorteia de novo gênero, orientação, raça/cor e deficiência da `mock_pec_atendimentos` seguindo as referências. Mantém os campos vazios onde estavam. | SQL Editor do Neon, numa branch | 2 e 3 |
| `02_modelo_relacional.sql` | Cria `pessoa`, `atendimento`, `microarea`, `pessoa_deficiencia`, `distrito_sanitario` e as tabelas de categorias a partir da `mock_pec_atendimentos`. Baseado na modelagem do Felipe. | SQL Editor do Neon, depois do 01 | 2.1 |
| `03_testes_validacao.py` | Teste z para uma proporção, IC 95% de Wilson, tolerância e qui-quadrado de aderência. Imprime as tabelas da seção 5. | Python 3 com `scipy` e `numpy` | 4 e 5 |
| `04_testes_microarea.sql` | Teste qui-quadrado de independência entre microárea e cada variável, com p-valor por permutação, e as checagens de estrutura. Só lê dados. | SQL Editor do Neon, depois do 02 | 5.3 |

## Como os sorteios funcionam

Cada linha recebe um número "aleatório" entre 0 e 1 calculado a partir do
próprio `id_atendimento` e do nome do campo:

```sql
('x' || substr(md5(id_atendimento::text || ':' || campo), 1, 8))::bit(32)::bigint / 4294967296.0
```

Cada categoria ocupa uma faixa de 0 a 1 do tamanho da sua probabilidade
(tabelas `prob_*` no script 01), e a linha fica com a categoria cuja faixa
contém o seu número. Como o número depende só do id, rodar de novo dá
exatamente o mesmo resultado.

A orientação sexual é sorteada depois do gênero, dentro do perfil
masculino, feminino ou misto, como no modelo da aula 9. Assim não aparecem
combinações que a ficha não admite, como homem cis lésbica.

## Conferências feitas

- O script 01, rodado só para leitura sobre a branch, reproduz os sete campos
  ajustados nas 54.752 linhas, sem nenhuma diferença.
- Os sorteios do script 02 (pessoa, atendimento e deficiência por pessoa)
  também reproduzem as tabelas da branch sem diferença. A lista de microáreas
  tem a mesma assinatura (hash) da branch do Felipe.
- O script 03 reproduz os números das seções 5.1 e 5.2. Há só duas
  diferenças de arredondamento na terceira casa da coluna "Diferença":
  amarela dá −0,006 p.p. (o relatório tem −0,007) e "Outro" do gênero dá
  +0,025 p.p. (o relatório tem +0,026).
- Os dois scripts SQL também foram rodados do início ao fim num PostgreSQL
  vazio, com tabelas de teste, para garantir que não têm erro de sintaxe.

## Histórico (o que mudou até a versão final)

1. A raça/cor foi sorteada primeiro com as proporções por distrito da tabela
   `mock_populacao_negra_distrito`. Essa tabela não tem fonte, e o total
   ficou fora do Censo. A versão final usa a proporção do Recife inteiro,
   igual em todos os distritos.
2. A deficiência foi sorteada primeiro dividindo pela população total. A
   versão final usa a população de 2 anos ou mais (1.460.199, SIDRA 10125),
   que é a base do Censo.

O script 01 já está na versão final: rodar uma vez dá o estado atual da branch.

## Para aplicar na production

Só quando o grupo decidir. Antes, guarde uma cópia da tabela:

```sql
CREATE TABLE mock_pec_atendimentos_backup_20261118 AS TABLE mock_pec_atendimentos;
```

Depois, rode o `01_ajuste_proporcoes.sql` e, se quiserem o modelo
relacional, o `02_modelo_relacional.sql`.
