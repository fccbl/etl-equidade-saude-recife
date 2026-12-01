# EquiDados: conferência dos números do relatório de validação

Resumo para o professor (Marco Mialaret). Compara os números do relatório e do código da aula 9 com os que o pipeline do projeto obtém
direto dos órgãos (IBGE, Dados Recife). Tudo é reproduzível pela página **Conciliação** do sistema.

## 1. Resultado em uma linha
De **40 números** conferidos, **24 batem**, 2 têm diferença conhecida e explicada, 8 são uma diferença de método (item 3),
4 são parâmetros de publicações (PNS, Spizzirri) que não vêm de API, e **2 estão em aberto** (item 2; um deles também é parâmetro de publicação).

Destaques que batem exatamente: população total (1.488.920), as 5 categorias de raça/cor, deficiência (122.531 de 1.460.199),
razão de sexo (84,9) e **os adultos 18+ dos 8 distritos, na unidade** (total 1.161.697).

## 2. Duas perguntas
1. **O 71.401 de deficiência visual.** O relatório cita a tabela 10133 do SIDRA. A tabela 10127, que o pipeline extrai, dá **71.402**
   (as demais categorias batem). A diferença é de 1 pessoa e não altera nenhum teste. De onde vem o 71.401?
2. **O 1,8% de LGB no Brasil (PNS 2019).** O slide 5 da aula 9 mostra homo 1,2% + bissexual 0,7% = 1,9%, e o fator do Recife usa
   2,5% ÷ 1,8%. O 1,8% é a soma exata das taxas por sexo (1,4+0,5 e 0,9+0,8, ponderadas) ou um arredondamento?

## 3. Uma decisão de método: a referência racial por distrito
O relatório aplicou a proporção do Recife inteiro (pretos e pardos = **60,79%**) a todos os distritos, porque não havia fonte por distrito.
**Agora há**: o IBGE publica o Censo 2022 agregado por bairro (94 bairros), e o mapeamento bairro → distrito vem do Dados Recife.
Reproduzi com ele os adultos por distrito do relatório sem nenhuma diferença, o que confirma a origem daqueles números.

| Distrito | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 |
|---|---|---|---|---|---|---|---|---|
| Pretos e pardos, Censo 2022 (%) | 63,4 | 67,2 | **39,9** | 61,0 | 66,0 | **47,4** | 70,3 | 71,5 |
| Usado no relatório (%) | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 |

Criei um cenário à parte, `base_territorial`, em que **só a raça/cor** segue a proporção real de cada distrito (todo o resto é idêntico ao
cenário `base`, o que um teste comprova). A validação por distrito mostra o contraste:

| Cenário | Distritos compatíveis com o Censo (IC 95%) |
|---|---|
| `base` (método do relatório) | 1 de 8 |
| `base_territorial` | 7 de 8 (o oitavo passa a 99%) |

**Proposta:** manter o `base` como o cenário do relatório validado (nada mudou nele) e usar o `base_territorial` quando a análise for por distrito
(por exemplo, o mapa de gap racial). **Decisão do professor:** isso está de acordo, ou prefere que o método do relatório passe a ser o territorial?

## 4. Outros pontos para registrar
- **18+ aproximado.** O Censo por bairro traz faixas de 5 anos, então o relatório calculou 18+ = 20+ mais 40% da faixa 15–19. Isso subestima em
  7.590 adultos (0,65%) frente ao valor exato do SIDRA (1.169.287), que só existe para o município.
- **47 pessoas.** A soma das 5 categorias de raça/cor (1.488.873) difere do total oficial (1.488.920). O relatório usa a soma nas proporções e o
  gerador usa o total. Efeito de 0,003%.
- **Distrito sanitário × RPA.** Em 17 dos 94 bairros (21% da população, por exemplo Cohab e Ibura) o distrito do Dados Recife difere da RPA do IBGE.
  Usei o do Dados Recife, que é o da Secretaria de Saúde e o que reproduz o relatório. Vale confirmar que é essa a divisão desejada.
- **Razão de sexo.** O arquivo por bairro dá 84,2 homens por 100 mulheres; o valor municipal do SIDRA (84,9) é o correto para esse indicador.
- **Tolerância por subgrupo.** A regra de 1 p.p. do relatório vale para o município (n de dezenas de milhares). Por distrito o n é de alguns
  milhares, e oscilações de cerca de 1 p.p. são compatíveis com o acaso; por isso, para distritos, o critério é a referência estar dentro do IC.
- **Universo.** As proporções da PNS valem para adultos (18+); a base sintética as aplica a quem tem 10 anos ou mais (regra da Secretaria).
  Está registrado como hipótese H9.

## 5. Como conferir
- Página **Conciliação** do sistema: os 40 números, de onde vem cada um e a situação. Também baixa em CSV.
- Página **Validação**: os testes do relatório sobre os dados que estão no banco.
- Os quatro scripts originais (01 a 04) estão em `inferencia/validacao/`, sem alteração.
- Fontes: IBGE, Censo 2022 (SIDRA 9605, 9514, 10127 e Agregados por Bairro em ftp.ibge.gov.br) e portal Dados Recife.
