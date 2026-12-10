# EquiDados: conciliação dos números do relatório de validação

Documento destinado ao professor Marco Mialaret. Compara os números do relatório e do código da aula 9 com os obtidos pelo pipeline do projeto diretamente das fontes oficiais (IBGE e Dados Recife). Todo o conteúdo pode ser reproduzido pela página **Conciliação** do sistema.

## 1. Resumo

Foram conferidos **40 números**:

| Situação | Quantidade |
|---|---:|
| Coincidem | **24** |
| Diferença conhecida e explicada | 2 |
| Diferença de método (seção 3) | 8 |
| Parâmetros de publicações (PNS, Spizzirri), que não vêm de API | 4 |
| Em aberto (seção 2; um deles também é parâmetro de publicação) | **2** |

Coincidem exatamente: população total (1.488.920), as 5 categorias de raça/cor, deficiência (122.531 de 1.460.199), razão de sexo (84,9) e os adultos de 18 anos ou mais dos 8 distritos, na unidade (total de 1.161.697).

## 2. Pontos em aberto

**2.1 Deficiência visual (71.401).** O relatório cita a tabela 10133 do SIDRA. A tabela 10127, extraída pelo pipeline, informa **71.402**, e as demais categorias coincidem. A diferença é de uma pessoa e não altera nenhum teste.
*Pergunta:* qual é a origem do valor 71.401?

**2.2 LGB no Brasil (PNS 2019): 1,8%.** O slide 5 da aula 9 apresenta homossexual 1,2% + bissexual 0,7% = 1,9%, e o fator do Recife usa 2,5% ÷ 1,8%.
*Pergunta:* o 1,8% é a soma exata das taxas por sexo (1,4 + 0,5 e 0,9 + 0,8, ponderadas) ou um arredondamento?

## 3. Decisão de método: referência racial por distrito

O relatório aplicou a proporção do Recife inteiro (pretos e pardos = **60,79%**) a todos os distritos, por não haver fonte por distrito. Essa fonte passou a existir: o IBGE publica o Censo 2022 agregado por bairro (94 bairros), e o mapeamento de bairro para distrito vem do Dados Recife. Com ele, os adultos por distrito do relatório foram reproduzidos sem nenhuma diferença, o que confirma a origem daqueles números.

| Distrito | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pretos e pardos, Censo 2022 (%) | 63,4 | 67,2 | **39,9** | 61,0 | 66,0 | **47,4** | 70,3 | 71,5 |
| Usado no relatório (%) | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 | 60,8 |

Foi criado um cenário separado, `base_territorial`, em que **apenas a raça/cor** segue a proporção real de cada distrito. Todo o resto é idêntico ao cenário `base`, o que é comprovado por teste. A validação por distrito mostra o contraste:

| Cenário | Distritos compatíveis com o Censo (IC 95%) |
|---|---|
| `base` (método do relatório) | 1 de 8 |
| `base_territorial` | 7 de 8 (o oitavo passa a 99%) |

**Proposta:** manter o `base` como o cenário do relatório validado, sem alterações, e usar o `base_territorial` nas análises por distrito, como o mapa de gap racial.
**Decisão solicitada:** a proposta está de acordo, ou o método territorial deve passar a ser o padrão?

## 4. Demais registros

- **18+ aproximado.** O Censo por bairro traz faixas de 5 anos, então o relatório calculou 18+ como 20+ mais 40% da faixa de 15 a 19. O resultado subestima 7.590 adultos (0,65%) em relação ao valor exato do SIDRA (1.169.287), que só existe para o município.
- **Diferença de 47 pessoas.** A soma das 5 categorias de raça/cor (1.488.873) difere do total oficial (1.488.920). O relatório usa a soma nas proporções, e o gerador usa o total. O efeito é de 0,003%.
- **Distrito sanitário e RPA.** Em 17 dos 94 bairros (21% da população, como Cohab e Ibura), o distrito do Dados Recife difere da RPA do IBGE. Foi adotado o do Dados Recife, que é o da Secretaria de Saúde e o que reproduz o relatório. *Solicita-se confirmar se é essa a divisão desejada.*
- **Razão de sexo.** O arquivo por bairro indica 84,2 homens por 100 mulheres. O valor municipal do SIDRA (84,9) é o correto para esse indicador.
- **Tolerância por subgrupo.** A regra de 1 p.p. do relatório vale para o município (n na casa das dezenas de milhares). Por distrito, o n é de alguns milhares, e oscilações de cerca de 1 p.p. são compatíveis com o acaso. Por isso, para distritos, o critério adotado é a referência estar dentro do IC.
- **Universo.** As proporções da PNS valem para adultos (18 anos ou mais), mas a base sintética as aplica a pessoas com 10 anos ou mais (regra da Secretaria). O ponto está registrado como hipótese H9.

## 5. Como conferir

- **Página Conciliação:** os 40 números, a origem de cada um e a situação. Também permite baixar em CSV.
- **Página Validação:** os testes do relatório sobre os dados que estão no banco.
- **Scripts originais:** os quatro scripts (01 a 04) estão em `inferencia/validacao/`, sem alterações.
- **Fontes:** IBGE, Censo 2022 (SIDRA 9605, 9514, 10127 e Agregados por Bairro, em ftp.ibge.gov.br) e portal Dados Recife.
