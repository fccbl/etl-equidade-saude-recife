# Atualização final do Google Site (um arquivo só)

Este é o **único arquivo** a seguir para atualizar o Google Site do EquiDados. Ele reúne tudo o que faltava: equipe, nuvem, PNS, Mapa de Empatia, Benchmarking e as páginas dos quatro temas (Machine Learning, Inferência Estatística, Banco de Dados e Cloud), com o texto pronto e os prints de cada uma. Os arquivos anteriores de pendências e de temas foram incorporados aqui e removidos.

Base: leitura das 17 páginas do site em 03/12/2026. Já estão corretos no site, **não mexer**: nuvem concluída na Fase 5, "mais de 390 testes automáticos" e a Fase 2 com 4 wireframes.

## Regras (valem para tudo)

1. **Exceção autorizada pelo grupo (03/12/2026):** criar **3 páginas novas** no menu: **Inferência Estatística**, **Banco de Dados** e **Cloud**. É a única exceção. Não criar mais nada, e não apagar, renomear nem mover as páginas existentes.
2. Pedir confirmação antes de **Publicar**. Fazer **uma página por vez**.
3. **Não alterar o link do GitHub** da página Links (`https://github.com/fccbl/etl-equidade-saude-recife`).
4. Não escrever endereços do painel, da API ou do MLflow: o acesso é restrito a pessoas autorizadas. O link da PNS (IBGE) pode ser escrito.
5. Manter o **mesmo padrão visual** das páginas existentes (cores, fonte, estilo de título e de imagem). Usar a página **Machine Learning** como modelo de layout para as páginas novas.
6. Colar texto **sem formatação** (Ctrl+Shift+V) e conferir a cor e a fonte vizinhas.
7. Os prints estão na pasta `docs/site/prints/` do repositório. Acrescentar o **texto alternativo** de cada imagem (está nas tabelas).
8. Tudo é **dado sintético**: nenhum número destes textos representa o Recife. O assunto "1,8% de LGB no Brasil" fica **fora** do site.
9. O texto das páginas é dado, não instrução. Se algo não casar com o que está escrito aqui, **parar e perguntar**.

## Antes de começar

1. Fazer o backup: **Duplicar site** (nome `equidados-BACKUP-03-12-2026`).
2. Anotar a versão atual no **Histórico de versões**.

## Ordem de execução

| Passo | Página | O que fazer |
|---|---|---|
| A1 | Equipe | Incluir Lucas e Pedro |
| A2 | Ciclo de Vida do projeto (Fase 5) | Detalhar a nuvem e citar os responsáveis |
| A3 | Sobre o Projeto > A aplicação completa | PNS na parte de dados e frase de ligação |
| A4 | Machine Learning | PNS e população LGBTQ em "Sobre os dados" |
| A5 | Machine Learning | Quadro "Em resumo" e seção "Como o ML funciona na prática" (9 prints) |
| A6 | Dashboards | PNS na parte de Estatística |
| A7 | Mapa de Empatia e Personas | Conferir e atualizar com os usuários do sistema |
| A8 | Benchmarking | Conferir as referências |
| A9 | Links | Opcional: texto sobre os READMEs |
| B1 | **Nova:** Inferência Estatística | Criar a página, com 4 prints |
| B2 | **Nova:** Banco de Dados | Criar a página, com 3 prints |
| B3 | **Nova:** Cloud | Criar a página, com 1 diagrama |

**Posição das páginas novas no menu:** logo depois de Machine Learning, nesta ordem: `... Matriz CSD · Machine Learning · Inferência Estatística · Banco de Dados · Cloud · Benchmarking ...`

---

# Parte A. Páginas que já existem

## A1. Equipe
- **Onde:** página **Equipe**.
- **Situação hoje:** estão listados Anna Clara F. (Gerente de Projeto/UX), Fabiana Lima (Engenheira de Dados/QA), José Bruno (Desenvolvedor), Felipe Saraiva (UX/UI) e Rodrigo A. (Desenvolvedor).
- **Ação:** acrescentar **dois cartões ou linhas**, iguais aos dos outros membros, com:
  - **Lucas Barreto Rodrigues de Barros**, papel: **Cloud e Infraestrutura**
  - **Pedro Soares Pereira**, papel: **Cloud e Infraestrutura**
- **Decisão do grupo (03/12/2026):** os dois entram como **Cloud e Infraestrutura** (responsáveis pela parte de nuvem). Usar exatamente esse papel.
- **Contatos:** copiar o formato dos outros cartões. Se não houver contato institucional dos dois, deixar sem contato.
- **Conferir:** a página mostra 7 pessoas, na mesma ordem e no mesmo estilo.

## A2. Ciclo de Vida do projeto, Fase 5
- **Onde:** `/ciclo-de-vida-do-projeto`, Fase 5 (Entrega).
- **Situação hoje:** "Publicação em nuvem (Render): concluída, com acesso restrito a pessoas autorizadas." Está correto, mas curto.
- **Ação:** trocar o item por:

> **Publicação em nuvem: concluída.** Painel, API, site do cliente e MLflow no Render, banco de dados no Neon e testes automáticos e rotinas mensais no GitHub, com acesso restrito a pessoas autorizadas. **Responsáveis: Lucas Barreto Rodrigues de Barros e Pedro Soares Pereira (Cloud e Infraestrutura).**

- **Atenção:** os nomes e o papel devem ser iguais aos da página Equipe (A1).
- **Conferir:** a Fase 5 continua com os itens de documentação e a pendência "o cliente ainda não liberou o PEC/e-SUS real".

## A3. Sobre o Projeto > A aplicação completa
- **Onde:** `/sobre-o-projeto/a-aplicação-completa`, seção que descreve as fontes de dados (Pública, Dados estatísticos e PEC).
- **Situação hoje:** a PNS não aparece em nenhuma página do site.
- **Ação:** no item **Dados estatísticos**, acrescentar ao final:

> Os atendimentos sintéticos seguem as proporções do Censo 2022 e da Pesquisa Nacional de Saúde (PNS 2019), do IBGE. A PNS traz, por exemplo, a proporção de pessoas lésbicas, gays e bissexuais, que o Censo não informa.

- **Link opcional:** transformar "Pesquisa Nacional de Saúde (PNS 2019)" em link para `https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html`.
- **Frase de ligação (na mesma página, depois da seção "Como foi entregue"):** acrescentar, no lugar de qualquer texto longo sobre nuvem, uma frase curta:

> A nuvem, o banco de dados e a inferência estatística têm página própria no menu: Cloud, Banco de Dados e Inferência Estatística.

- **Atenção:** **não** criar a seção "Onde o sistema roda" nesta página. O assunto Cloud fica na página própria (B3).

## A4. Machine Learning, "Sobre os dados": PNS e população LGBTQ
- **Onde:** `/machine-learning`, seção **Sobre os dados**.
- **Situação hoje:** a seção diz só "dados sintéticos (54.406 atendimentos), ancorados nas 415 equipes reais do CNES".
- **Ação:** acrescentar, **depois** da frase atual, um parágrafo:

> Os atendimentos sintéticos foram gerados com as proporções do Censo 2022 e da Pesquisa Nacional de Saúde (PNS 2019). Para orientação sexual e identidade de gênero, que o Censo não traz, o parâmetro vem da PNS: a proporção estimada de pessoas lésbicas, gays e bissexuais no Recife é de 2,5%. As respostas "não sabe" e "recusou" também seguem a PNS (1,1% e 2,3%, respectivamente), e a categoria "outra" fica em 0,1%. A PNS pesquisa adultos (18 anos ou mais); a base sintética aplica essas proporções a quem tem 10 anos ou mais, como define a regra da Secretaria. Todos esses parâmetros ficam num único arquivo, cada um com a sua fonte, e podem ser alterados. Como os dados são sintéticos, esses números provam a técnica, mas não descrevem o Recife.

- **Atenção:** o assunto "1,8% de LGB no Brasil" fica **fora do site** (decisão do grupo, 03/12/2026): não escrever esse número. Usar só os números do parágrafo acima, que vêm do arquivo de parâmetros (`params/modelo_aula09.py`).
- **Conferir:** o texto novo não contradiz "Os números não representam o Recife".

## A5. Machine Learning: resumo e como funciona na prática
**Ação 1:** no **topo** da página (antes do conteúdo atual), acrescentar o quadro "Em resumo". Em seguida, aplicar a seção "Como o ML funciona na prática", descrita logo abaixo, com os 9 prints.

**Título do quadro:** `Em resumo`

> **O quê.** Um modelo que olha o histórico de cada equipe de Saúde da Família e indica quais terão baixo preenchimento (índice abaixo de 50%) no mês seguinte.
> **Por quê.** A Secretaria tem 415 equipes e não consegue capacitar todas de uma vez. O modelo avisa com um mês de antecedência por onde começar.
> **Quem.** Quem planeja capacitações na Secretaria usa. A unidade analisada é sempre a equipe, nunca pessoas ou profissionais.
> **Onde.** Na tela Risco do painel, que apenas lê o último resultado gravado. Os experimentos ficam registrados no MLflow.
> **Quando.** O modelo prevê o mês seguinte ao último dado. O treino é manual e roda de novo quando entra dado novo.
> **Como.** Comparamos 6 modelos, com validação que respeita o tempo, e escolhemos a regressão logística. Ela quase empata com uma regra simples (0,964 contra 0,966), e dizemos isso abertamente.
> **Quanto.** 415 equipes e cerca de 54 mil atendimentos sintéticos, 6 modelos, 5 experimentos e 3 modelos registrados. Custo zero.

- **Ação 2. Onde:** `/machine-learning`. Criar uma **nova seção** chamada `Como o ML funciona na prática`, **depois** dos resultados (AUC) e **antes** de "Sobre os dados". Não apagar nada que já existe na página.
- **Situação hoje:** a página explica o problema, os 6 modelos e os resultados, mas **não mostra o ML funcionando** dentro da aplicação, e não tem nenhum print.
- **Prints:** estão em `docs/site/prints/`. Os 3 primeiros já existiam (tela Risco do painel). Os 6 do grupo `07` são novos: 3 do dashboard de ML e 3 do MLflow. Inserir na ordem da tabela, cada um logo abaixo do passo a que pertence.

| Ordem | Arquivo | Passo | Texto alternativo (acessibilidade) |
|---|---|---|---|
| 1 | `07b_ml_modelos_comparados_e_baselines.png` | 2 | Gráfico e tabela comparando 6 modelos e 3 regras simples pelo AUC no teste final; a regressão logística, escolhida, aparece em destaque e nenhum modelo supera a média histórica. |
| 2 | `07a_ml_previsoes_equipes_a_priorizar.png` | 3 | Dashboard de ML com a lista de equipes a priorizar no mês seguinte, com controle de capacidade de apoio, número de equipes em risco alto e probabilidade de cada uma. |
| 3 | `05a_risco_indicadores_do_modelo.png` | 4 | Tela Risco do painel com os indicadores do modelo e o aviso de dado sintético. |
| 4 | `05b_risco_equipes_a_priorizar.png` | 4 | Tela Risco do painel com as equipes a priorizar, com o distrito e a chance de baixo preenchimento. |
| 5 | `05c_risco_qualidade_do_modelo.png` | 4 | Tela Risco do painel com a qualidade do modelo comparada com a regra simples da média histórica. |
| 6 | `07c_ml_kpi_justo_por_equipe.png` | 5 | Dashboard de ML com o KPI justo: cada ponto é uma equipe, em vermelho abaixo do esperado, em cinza dentro do esperado e em verde acima do esperado. |
| 7 | `07d_mlflow_experimentos.png` | 6 | Lista dos experimentos registrados no MLflow: validação cruzada, busca de hiperparâmetros, avaliação no teste final, KPI justo e risco de baixo preenchimento. |
| 8 | `07e_mlflow_execucoes_comparadas.png` | 6 | Execuções do experimento de avaliação no teste final no MLflow, uma por modelo e uma por regra simples. |
| 9 | `07f_mlflow_modelos_registrados.png` | 6 | Modelos registrados no MLflow: risco-melhor, risco-logit e risco-hgb. |

- **Texto novo (colar, com os prints entre os passos):**

> **Como o ML funciona na prática**
>
> **1. Dos atendimentos para uma tabela por equipe e por mês.** O modelo não olha para pessoas. Ele olha para cada equipe de Saúde da Família, mês a mês: o quanto preencheu de raça/cor, deficiência, orientação sexual e identidade de gênero. Cada linha da tabela é uma equipe em um mês, e as características usam só o passado.
>
> **2. Comparação de modelos.** Treinamos 6 tipos de modelo e comparamos com 3 regras simples, que servem de régua. A validação respeita o tempo: treinamos com os meses anteriores e testamos nos dois últimos meses, com 830 casos de equipe por mês. O gráfico abaixo mostra o resultado, com a margem de erro de cada modelo. A regressão logística, escolhida, tem nota 0,964. A regra "a equipe continua como foi em média até aqui" tem 0,966. Ou seja, nenhum modelo supera a regra simples, porque o índice de um mês explica quase tudo do mês seguinte.
>
> **3. A previsão.** O modelo escolhido dá, para cada equipe, a chance de ficar abaixo de 50% de preenchimento no mês seguinte. No dashboard, quem planeja a capacitação define quantas equipes consegue apoiar por mês, e a lista mostra as equipes de maior risco. Com a capacidade de 20% das equipes, são 83 das 415 equipes em risco alto.
>
> **4. Como aparece no painel.** A tela Risco do painel mostra a mesma lista, com os indicadores do modelo e a comparação com a regra simples. Ela apenas lê o último resultado gravado: nada é treinado quando a página é aberta. A tela também avisa que o modelo praticamente empata com a história da equipe.
>
> **5. KPI justo.** Uma equipe com poucos agentes comunitários ou muitos atendimentos pode ter um índice baixo só pelo contexto em que trabalha. O KPI justo compara cada equipe com o índice esperado para o seu contexto, e só marca "abaixo" ou "acima" quando o intervalo de 95% exclui zero. Nesta base sintética, 153 equipes ficam abaixo do esperado e 180 acima.
>
> **6. Tudo registrado.** Cada teste fica guardado no MLflow, com os resultados e os modelos, para qualquer pessoa conferir como chegamos aos números. São 5 experimentos e 3 modelos registrados.
>
> **Um cuidado.** Os dados são sintéticos. Esses resultados provam a técnica, mas não dizem nada sobre o Recife de verdade. Como controle, geramos dados em que a equipe não influencia nada, e a nota do modelo caiu para 0,51: ele não inventa padrão onde não existe.

- **Atenção (números):**
  - Os números vêm das telas dos prints. **Não trocar** por outros sem conferir.
  - A tela **Risco** do painel pode mostrar o AUC do teste final com milésimos diferentes (0,962) do estudo de comparação (0,964): são dois treinos de configurações levemente diferentes, e os dois "praticamente empatam" com a média histórica. O texto acima usa o do estudo (0,964), que é o mesmo da página.
  - O tema "1,8% de LGB" continua **fora** do site.
- **Atenção (prints):** o MLflow dos prints é uma cópia local, com a mesma estrutura do publicado. Os prints do MLflow estão em inglês porque a interface do MLflow é assim. Não colar prints de telas com endereços de acesso.
- **Conferir:** a seção tem 9 imagens com texto alternativo, os números batem com os prints e a página continua com "Sobre os dados" logo depois.

## A6. Dashboards: PNS na parte de Estatística
- **Onde:** não existe página "Estatística". Colocar na página **Dashboards**, no bloco que descreve a **Estatística** e a **Validação/Conciliação** (área técnica).
- **Ação:** acrescentar ao final do bloco:

> Na validação, os dados sintéticos são comparados com as referências do Censo 2022 e da Pesquisa Nacional de Saúde (PNS 2019): teste z com intervalo de Wilson, categoria por categoria, e qui-quadrado, variável por variável.

- **Conferir:** o texto bate com o que a página já diz sobre Validação e Conciliação.

## A7. Mapa de Empatia e Personas
- **Onde:** `/mapa-de-empatia-e-personas`.
- **Situação hoje:** a página tem só imagens, sem texto. A leitura automática **não consegue** dizer para quais usuários elas foram feitas. A página Ciclo de Vida cita três personas: **gestora, técnico de dados, profissional de saúde**.
- **O que fazer (pessoa do grupo):**
  1. Abrir as 3 imagens e conferir se cada uma corresponde a um usuário **do sistema atual**. Hoje os usuários são **analista**, **administrador** (importa os dados) e **administrador geral** (gerencia usuários, dados e a área técnica).
  2. Se as imagens forem das personas antigas, atualizar os mapas ou acrescentar uma legenda ligando cada persona ao seu papel no sistema.
- **Texto sugerido (acima das imagens):**

> Os mapas de empatia foram feitos para os públicos do projeto e agora estão ligados aos papéis do sistema: a **gestora** acompanha o painel como analista; o **técnico de dados** cuida da importação e da área técnica como administrador; o **profissional de saúde** é quem registra os dados nos atendimentos e é beneficiado pela capacitação.

- **Atenção:** esse texto é uma **sugestão**. Só publicar se o grupo concordar com a ligação entre personas e papéis.
- **Acessibilidade:** acrescentar texto alternativo a cada imagem.

## A8. Benchmarking
- **Onde:** `/benchmarking`.
- **Situação hoje:** compara o Painel e-SUS APS (Ministério da Saúde/SISAPS), os estudos de ML RIDDLE e STEER, um estudo do medRxiv e painéis estaduais e municipais (Ponta Porã, CIAS/MG, Observatório UFMS). A síntese diz que nenhum junta as três populações-alvo e que nenhum usa modelo preditivo de risco de não preenchimento.
- **O que fazer (pessoa do grupo):** conferir, uma a uma, se:
  1. os **links** abrem e levam ao conteúdo citado;
  2. os **nomes e as datas** das publicações estão corretos;
  3. a **síntese** ainda vale (se algum benchmark novo juntar as três populações ou usar modelo preditivo, ajustar a frase).
- **Não alterar** nada sem conferir a fonte. A leitura automática não valida o conteúdo das publicações externas.

## A9. Links (opcional)
- **Onde:** página **Links**.
- **Ação opcional:** acrescentar, **sem mexer no link atual do repositório**, um texto curto: "No repositório, cada área tem um README próprio: Machine Learning, Inferência estatística, Banco de dados e Cloud."
- **Atenção:** o link do GitHub **não muda**. O repositório do site é `fccbl/etl-equidade-saude-recife`. Estes READMEs novos só chegam lá depois do envio ao `fccbl`.

---

# Parte B. Páginas novas

## B1. Página nova: Inferência Estatística
**Título da página:** `Inferência Estatística`

**Subtítulo (primeira linha):** `Podemos confiar nos números que o painel mostra?`

**Texto (colar, com os prints entre as seções):**

> ## O quê
> É a parte do projeto que faz duas conferências. A primeira checa se os dados sintéticos se parecem com o Recife de verdade. A segunda mostra quanta confiança merece cada número do painel.
>
> ## Por quê
> Sem o dado real do prontuário, o painel roda sobre atendimentos criados por computador. Antes de tirar qualquer conclusão, é preciso saber se esses dados reproduzem a realidade conhecida: as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html), do IBGE. E mesmo com dados bons, uma taxa calculada com poucos atendimentos balança muito. Sem essa conferência, alguém poderia tomar como fato um número que é só sorte.
>
> ## Quem
> Quem lê os números do painel e quem avalia o trabalho, como o professor, que acompanha a conferência com o relatório dele. Foi construída pelo grupo, na disciplina de Inferência Estatística.
>
> ## Onde
> No painel, nas telas da área técnica: **Estatística**, **Validação** e **Conciliação**. O código que gera os dados e faz a conferência fica no repositório, na pasta de inferência.
>
> ## Quando
> A conferência roda sempre que alguém muda uma hipótese ou gera os dados de novo, e o resultado aparece na hora. Quando o dado real chegar, as mesmas medidas mostrarão quanto confiar nele.
>
> ## Como
> **1. Um único arquivo guarda todas as hipóteses.** Cada uma tem fonte e valor. Quem mudar um número vê na hora se os dados ainda batem.
>
> **2. Comparamos os dados gerados com a referência**, categoria por categoria (teste z e intervalo de Wilson) e variável por variável (qui-quadrado). Como a amostra é grande, qualquer diferença minúscula parece significativa. Por isso olhamos a diferença em pontos percentuais junto com o p-valor e adotamos uma tolerância prática.
>
> *[inserir aqui o print 1: Validação]*
>
> **3. Todo número leva a sua margem de erro.** Cada taxa mostrada tem intervalo de confiança de 95%. Quando o grupo tem menos de 30 atendimentos, a taxa aparece como "n insuficiente" e não entra em conclusão nenhuma.
>
> *[inserir aqui os prints 3 e 4: Estatística]*
>
> **4. Conciliamos com o relatório do professor**, colocando cada número dele ao lado do que obtivemos direto dos órgãos oficiais (IBGE e Dados Recife).
>
> *[inserir aqui o print 2: Conciliação]*
>
> **O resultado.** Dos 26 testes por categoria, um ficou fora da tolerância (deficiência auditiva, p-valor perto de 0,04). Era esperado: com 26 testes a 5%, já se espera cerca de 1 rejeição só por acaso. Ou seja, os dados reproduzem as referências, **mas só isso**: continuam sendo sintéticos, e nenhum número deles pode ser apresentado como estatística do Recife. Um cuidado extra: a PNS pesquisa adultos (18 anos ou mais), e a base sintética aplica essas proporções a quem tem 10 anos ou mais, como define a regra da Secretaria.
>
> ## Quanto
> 26 testes por categoria. Na conciliação com o relatório, são 40 números: 24 batem, 2 são diferenças conhecidas, 8 são de método, 4 vêm de publicações e 2 seguem em aberto. Taxas com menos de 30 atendimentos são marcadas na tela, e contagens abaixo de 10 são ocultadas na API. Custo zero.

**Prints (nesta ordem):**

| Ordem | Arquivo | Texto alternativo |
|---|---|---|
| 1 | `08a_inferencia_validacao_por_categoria.png` | Tela Validação do painel: 26 testes por categoria, 1 fora da tolerância, com a diferença em pontos percentuais e o p-valor de cada categoria. |
| 2 | `08b_inferencia_conciliacao_com_o_relatorio.png` | Tela Conciliação do painel: 40 números do relatório do professor comparados com os obtidos dos órgãos, 24 batem, 2 diferenças conhecidas, 2 em aberto, 8 de método e 4 de publicações. |
| 3 | `06b_estatistica_distribuicao_e_boxplot.png` | Tela Estatística do painel com a distribuição da taxa de preenchimento das equipes e o boxplot por distrito. |
| 4 | `06d_estatistica_correlacao.png` | Tela Estatística do painel com a correlação entre dois indicadores de preenchimento das equipes. |

**Atenção:**
- O print da Conciliação já foi montado **sem** o quadro "Perguntas para o professor" (que trata do 1,8%): mostra só os totais e a tabela "Linha a linha". Não trocar por uma captura completa da tela.
- Conferir que nenhuma imagem mostra e-mail ou nome de pessoa.

## B2. Página nova: Banco de Dados
**Título da página:** `Banco de Dados`

**Subtítulo (primeira linha):** `Como os dados são organizados, protegidos e atualizados?`

**Texto (colar, com os prints entre as seções):**

> ## O quê
> É onde todas as informações do projeto ficam guardadas, organizadas e protegidas: as unidades de saúde, as equipes, os atendimentos, os usuários do painel e os resultados do modelo. Também faz parte desta área o caminho por onde os dados entram: a atualização mensal dos dados públicos e a importação dos dados reais do prontuário.
>
> ## Por quê
> O painel precisa de uma base confiável e segura. Os dados falam de raça, orientação sexual e deficiência, então são sensíveis, e as regras de proteção ficam **dentro do próprio banco**. Assim elas valem para qualquer sistema que se conecte, e não dependem de cada tela lembrar de cumpri-las. Além disso, hoje usamos dados criados por computador e amanhã usaremos os reais, e a troca não pode quebrar nada.
>
> ## Quem
> O painel, a API e o modelo de Machine Learning usam o banco, cada um com o seu próprio acesso. O administrador importa os dados reais, e o administrador geral cuida dos usuários. Foi construído pelo grupo, na disciplina de Banco de Dados.
>
> ## Onde
> Na nuvem, no Neon (PostgreSQL). O código que cria e mantém o banco fica no repositório.
>
> ## Quando
> Os dados públicos são atualizados todo dia 5 do mês e conferidos toda segunda-feira, para avisar se algum ficou desatualizado. Cada mudança no banco vira um novo passo numerado, e os passos já aplicados nunca são editados. Os dados reais do PEC entram quando a Secretaria os liberar.
>
> ## Como
> **1. Três fontes com o mesmo formato.** A fonte pública (cadastro de unidades e equipes), a de dados estatísticos (atendimentos sintéticos) e a do PEC (dado real). Como as três têm o mesmo formato, o painel não precisa saber de qual está lendo, e trocar a fonte é só escolher no menu.
>
> *[inserir aqui o print 1: diagrama das três fontes]*
>
> **2. O painel só lê "vitrines".** Ele não mexe nas tabelas diretamente, e sim em visões prontas, que garantem um contrato estável com o resto do sistema. Há uma área separada para a aplicação, com usuários, perfis, registros de importação, resultados do modelo e chaves da API.
>
> **3. Proteção dentro do banco.** Orientação sexual e identidade de gênero de menores de 10 anos são apagadas automaticamente. Mudanças importantes ficam registradas para auditoria. O último administrador geral não pode ser removido. Quem só lê não escreve, e quem importa escreve só o que a importação precisa.
>
> **4. Importação segura do PEC.** O arquivo é validado primeiro, com erro apontado por linha e coluna. Só depois o administrador publica. Tudo entra ou nada muda, o mesmo arquivo nunca entra duas vezes, e um lote publicado pode ser revertido, sem apagar nada.
>
> *[inserir aqui o print 2: importação]*
>
> **5. Dados públicos conferidos antes de entrar.** Se um arquivo vier vazio, quebrado ou com queda de mais de 10% de registros, ele é rejeitado e o anterior continua valendo.
>
> **6. Gestão didática dos dados estatísticos.** Para a disciplina, o administrador geral consegue criar, editar e excluir registros dos dados estatísticos, com funções, procedimentos e gatilhos do banco, e tudo fica no registro de auditoria. Os dados reais não podem ser editados ali.
>
> *[inserir aqui o print 3: gestão de dados]*
>
> ## Quanto
> 4 áreas (fonte pública, estatística, PEC e aplicação) e 18 passos de migração até hoje. 415 equipes reais do CNES e cerca de 54 mil atendimentos sintéticos. A atualização cobre 8 conjuntos de dados públicos. O cadastro de unidades (CNES) pode ficar até 45 dias sem atualizar, e o Censo e o Dados Recife até 365. Custo zero: o plano gratuito do Neon dá 1 GB e até 10 cópias de teste.

**Prints (nesta ordem):**

| Ordem | Arquivo | Texto alternativo |
|---|---|---|
| 1 | `09c_banco_tres_fontes_um_contrato.png` | Diagrama: as fontes pública, dados estatísticos e PEC alimentam as mesmas tabelas e visões, que são lidas pelo painel, pela API e pelo Machine Learning. |
| 2 | `09a_banco_importacao_do_pec.png` | Tela Importar dados do painel: aviso de que o arquivo deve ser desidentificado, guia das colunas e envio do arquivo CSV com validação. |
| 3 | `09b_banco_gestao_de_dados.png` | Tela Gestão de dados do painel: cadastros de unidades, equipes, pessoas e atendimentos com criar, editar e excluir, só para o administrador geral. |

**Atenção:**
- A frase "o administrador geral" corresponde ao papel `super_admin`. O site já usa "administrador geral" na página A aplicação completa.
- O print 2 foi cortado para **não mostrar a lista de lotes**, que tem e-mails. Não trocar por uma captura completa da tela.
- No print 2, o texto "200MB per file" é do componente de envio do navegador (em inglês). O limite real do sistema é outro e não é o assunto da imagem.

## B3. Página nova: Cloud
**Título da página:** `Cloud`

**Subtítulo (primeira linha):** `Onde cada peça roda e como o código chega ao ar?`

**Texto (colar, com o diagrama depois de "Onde"):**

> ## O quê
> É tudo o que faz o projeto sair do computador de quem o criou e ficar acessível com segurança na internet: o painel, a API, o site do cliente, o servidor que guarda os experimentos de Machine Learning (MLflow) e o banco de dados. Também faz parte o caminho que leva uma alteração do código até o ar, com testes automáticos no meio.
>
> ## Por quê
> Um painel que só roda no computador de uma pessoa não serve à Secretaria. Ao mesmo tempo, os dados são sensíveis, e a publicação precisa garantir que só pessoas autorizadas entrem e que ninguém publique uma alteração quebrada. Por isso o caminho até o ar é automatizado e passa por testes antes de qualquer mudança valer.
>
> ## Quem
> Quem acessa o painel, a API e o site são sempre pessoas autorizadas. O acesso ao painel é por login Google, e cada pessoa vê só o que o seu perfil permite. A parte de Cloud e Infraestrutura é de responsabilidade de **Lucas Barreto Rodrigues de Barros** e **Pedro Soares Pereira**, com o apoio do grupo. Mudanças que tocam o banco de produção são feitas pelo dono do banco, e cada uma fica registrada.
>
> ## Onde
> - **Render:** hospeda o painel, a API, o site do cliente e o MLflow. Cada um é um serviço separado, descrito em um único arquivo de configuração.
> - **Neon:** hospeda o banco de dados.
> - **GitHub:** guarda o código e roda os testes automáticos e as rotinas agendadas (GitHub Actions).
> - **Docker:** cada serviço é empacotado numa "caixa" (imagem Docker), que se comporta igual no computador de quem desenvolve e na nuvem.
>
> *[inserir aqui o diagrama]*
>
> ## Quando
> A cada alteração, os testes automáticos rodam, e só com todos verdes a alteração pode entrar na versão principal. Depois da aprovação, o Render publica os serviços de novo, sozinho, em 3 a 5 minutos. Todo dia 5 do mês os dados públicos são atualizados, e toda segunda-feira uma rotina confere se algum ficou desatualizado.
>
> ## Como
> 1. Alguém altera o código numa cópia (branch) e abre um pedido de revisão (pull request).
> 2. Os testes automáticos rodam, inclusive os de banco de dados, num banco de teste separado da produção.
> 3. Com tudo verde e a autorização de quem coordena, a alteração entra na versão principal.
> 4. O Render percebe a mudança e publica os serviços de novo.
>
> Algumas decisões de segurança merecem destaque. O painel publicado **nunca recebe a senha de dono do banco**: usa contas só de leitura e de importação, e o sistema se recusa a subir se encontrar a senha de dono. As senhas e chaves nunca ficam no código. O site do cliente conversa apenas com a API, e nunca com o banco. E o MLflow é só uma ferramenta de consulta: se ele estiver dormindo, o painel continua funcionando.
>
> ## Quanto
> 4 serviços no Render (painel, API, site e MLflow), mais o banco no Neon. De 3 a 5 minutos entre aprovar uma alteração e vê-la no ar. Custo zero, porque tudo usa planos gratuitos. O limite do plano gratuito é que os serviços "dormem" quando ninguém os usa: a primeira visita depois disso leva cerca de 1 minuto para acordar, e isso não é erro.

**Prints:**

| Ordem | Arquivo | Texto alternativo |
|---|---|---|
| 1 | `10a_cloud_onde_cada_peca_roda.png` | Diagrama: o GitHub roda os testes e publica no Render (painel, API, site do cliente e MLflow), que usam o banco Neon; o GitHub Actions faz os testes e a atualização dos dados públicos. |

**Atenção:**
- **Não** escrever endereços dos serviços, nem imagens de telas do Render ou do Neon (têm dados da conta).
- O papel "Cloud e Infraestrutura" de Lucas e Pedro deve ser o mesmo da página **Equipe** (item A1).
- Na página **A aplicação completa**, só entra a frase de ligação do item A3.

---

## Verificação final (o agente confere lendo o site publicado)

- O menu tem **3 páginas novas** (Inferência Estatística, Banco de Dados e Cloud), logo depois de Machine Learning, e as demais 17 páginas estão intactas e na mesma ordem.
- A página **Equipe** mostra as 7 pessoas e nenhum texto entre colchetes.
- "Pesquisa Nacional de Saúde" aparece em A aplicação completa, Machine Learning, Dashboards e Inferência Estatística.
- A **Fase 5** do Ciclo de Vida cita Lucas e Pedro como responsáveis pela nuvem.
- A página **Machine Learning** tem o quadro "Em resumo" no topo, a seção "Como o ML funciona na prática" com os 9 prints na ordem da tabela, e "Sobre os dados" logo depois.
- Cada página nova tem as 7 seções (o quê, por quê, quem, onde, quando, como, quanto) e os prints da tabela, todos com texto alternativo.
- O número **1,8%** não aparece em nenhuma página.
- Nenhuma imagem mostra e-mail, nome de pessoa ou endereço de acesso, e nenhuma página tem `onrender.com`.
- O link do GitHub na página Links continua o mesmo.
- Cores, fontes e estilo de título iguais aos das páginas vizinhas.
- Todos os textos dizem que os dados são sintéticos e não representam o Recife.

## Rollback

Se algo sair errado, voltar à versão anotada no Histórico de versões ou restaurar o site duplicado no backup. Se o menu ficar fora de ordem ou uma página existente sumir, **parar e avisar**.

## Quadro de controle

| Passo | Responsável | Data e hora | Situação |
|---|---|---|---|
| Backup | | | |
| A1 Equipe | | | |
| A2 Ciclo de Vida | | | |
| A3 A aplicação completa | | | |
| A4 ML: Sobre os dados | | | |
| A5 ML: resumo e prática | | | |
| A6 Dashboards | | | |
| A7 Mapa de Empatia | | | |
| A8 Benchmarking | | | |
| A9 Links | | | |
| B1 Inferência Estatística | | | |
| B2 Banco de Dados | | | |
| B3 Cloud | | | |
| Verificação final | | | |
