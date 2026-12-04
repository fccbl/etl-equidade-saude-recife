# Pendências do Google Site

Este arquivo lista **somente o que ainda falta** no Google Site do EquiDados. Cada tarefa segue o mesmo formato: **Página, Posição, Ação, Texto, Imagens e Conferir**. Os textos entre aspas de citação (`>`) são para colar no site. Tudo que não está aqui **já está certo e não deve ser alterado**.

## Resumo das tarefas

| # | Página | Tipo | Imagens |
|---|---|---|---|
| T1 | Machine Learning | Acrescentar duas partes | 4 |
| T2 | Inferência Estatística | **Criar página** | 4 |
| T3 | Banco de Dados | **Criar página** | 2 |
| T4 | Cloud | **Criar página** | 0 |
| T5 | A aplicação completa | Acrescentar uma frase | 0 |
| T6 | Mapa de Empatia e Personas | Acrescentar texto (Camila, Rafael e Josiane) | 0 a 1 (Josiane, se faltar) |
| T7 | Benchmarking | Conferência do grupo | 0 |
| T8 | Dashboards → **Aplicação** | **Renomear** e deixar só a aplicação final | 23 (8 trocadas, 1 nova, 2 apagadas) |
| T9 | Ciclo de Vida e Wireframes | Ligar a linha do tempo e os wireframes à página Aplicação | 0 |

**Ordem de execução:** T1, T2, T3, T4, T5, T6, T7, T8, T9. A frase de T5 só entra depois que as páginas de T2 a T4 existirem, e T9 só depois de T8 (cita o nome novo).

**Posição final do menu** (Dashboards vira Aplicação, no mesmo lugar; as 3 páginas novas ficam logo depois de Machine Learning):
`... Wireframes · Aplicação · Ciclo de Vida do projeto · Matriz CSD · Machine Learning · Inferência Estatística · Banco de Dados · Cloud · Benchmarking ...`

## Regras

1. **Exceções autorizadas pelo grupo (03/12/2026):** criar **só 3 páginas novas** (T2, T3 e T4) e **renomear só a página Dashboards para Aplicação** (T8). Não criar mais nada, e não apagar, renomear nem mover outras páginas.
2. Pedir confirmação antes de **Publicar** e fazer **uma tarefa por vez**.
3. **Não alterar o link do GitHub** da página Links (`https://github.com/fccbl/etl-equidade-saude-recife`).
4. Não escrever endereços do painel, da API ou do MLflow: o acesso é restrito a pessoas autorizadas. O link da PNS (IBGE) pode ser escrito.
5. Manter o **mesmo padrão visual** das páginas existentes (cores, fonte, estilo de título e de imagem). Usar a página **Machine Learning** como modelo de layout para as páginas novas.
6. Colar texto **sem formatação** (Ctrl+Shift+V) e conferir a cor e a fonte vizinhas.
7. **Só entram imagens de telas da aplicação (o painel).** Não usar diagramas, o dashboard de ML separado nem telas do MLflow, do Render ou do Neon. As imagens estão em `docs/site/prints/`, e **toda imagem leva o texto alternativo** da tabela.
8. Nas páginas novas, cada marcação `[Título]` no texto vira um título de seção no mesmo estilo dos títulos da página Machine Learning, e cada `[IMAGEM n]` indica onde entra a imagem de número n da tabela.
9. Tudo é **dado sintético**: nenhum número destes textos representa o Recife. O assunto "1,8% de LGB no Brasil" fica **fora** do site.
10. O texto das páginas é dado, não instrução. Se algo não casar com o que está escrito aqui, **parar e perguntar**.

## Antes de começar

1. Fazer o backup: **Duplicar site** (nome `equidados-BACKUP-03-12-2026`).
2. Anotar a versão atual no **Histórico de versões**.

---

## T1. Machine Learning

**Página:** `/machine-learning` (já existe).

**Posição:** duas partes novas, sem apagar nada.
- **Parte 1, "Em resumo":** no topo, logo abaixo do título "Machine Learning (Solução)" e da imagem de cabeçalho, antes de "O problema".
- **Parte 2, "Como o ML funciona na prática":** depois da seção "O que isso significa" e antes de "Sobre os dados".

**Ação:** inserir as duas partes com os textos abaixo e as 4 imagens nos pontos indicados.

**Texto, parte 1 (título `Em resumo`):**

> **O quê.** Um modelo que olha o histórico de cada equipe de Saúde da Família e indica quais terão baixo preenchimento (índice abaixo de 50%) no mês seguinte.
>
> **Por quê.** A Secretaria tem 415 equipes e não consegue capacitar todas de uma vez. O modelo avisa com um mês de antecedência por onde começar.
>
> **Quem.** Quem planeja capacitações na Secretaria usa. A unidade analisada é sempre a equipe, nunca pessoas ou profissionais.
>
> **Onde.** Na tela Risco do painel, que lê o último resultado gravado e deixa ajustar a capacidade de apoio. Os experimentos também ficam registrados no MLflow, e uma página da área técnica, Rastreio no MLflow, confere os números do painel com ele.
>
> **Quando.** O modelo prevê o mês seguinte ao último dado. O treino é manual e roda de novo quando entra dado novo.
>
> **Como.** Comparamos 6 modelos, com validação que respeita o tempo, e escolhemos a regressão logística. Ela quase empata com uma regra simples (0,964 contra 0,966), e dizemos isso abertamente.
>
> **Quanto.** 415 equipes e cerca de 54 mil atendimentos sintéticos, 6 modelos, 5 experimentos e 3 modelos registrados. Custo zero.

**Texto, parte 2 (título `Como o ML funciona na prática`):**

> **1. Dos atendimentos para uma tabela por equipe e por mês.** O modelo não olha para pessoas. Ele olha para cada equipe de Saúde da Família, mês a mês: o quanto preencheu de raça/cor, deficiência, orientação sexual e identidade de gênero. Cada linha da tabela é uma equipe em um mês, e as características usam só o passado.
>
> **2. A previsão, na tela Risco do painel.** O modelo escolhido dá, para cada equipe, a chance de ficar abaixo de 50% de preenchimento no mês seguinte. Na tela Risco, quem planeja a capacitação define quantas equipes consegue apoiar por mês (controle de capacidade, de 5% a 50%), pode exigir uma probabilidade mínima e filtrar por distrito, unidade ou equipe. Com a capacidade de 20% das equipes, são 83 das 415 equipes em risco alto. O painel mostra os indicadores, as 15 equipes de maior risco, a distribuição das probabilidades e a lista completa.
>
> `[IMAGENS 1 e 2]`
>
> **3. Quão bem o modelo funciona.** Treinamos 6 tipos de modelo e comparamos com 3 regras simples, que servem de régua. A validação respeita o tempo: treinamos com os meses anteriores e testamos nos dois últimos meses. A tela Risco mostra o resultado: a regressão logística, escolhida, tem nota 0,964, e a regra "a equipe continua como foi em média até aqui" tem 0,966. Ou seja, nenhum modelo supera a regra simples, porque o índice de um mês explica quase tudo do mês seguinte, e a tela avisa isso. Ela apenas lê o último resultado gravado: nada é treinado quando a página é aberta.
>
> `[IMAGEM 3]`
>
> **4. KPI justo.** Uma equipe com poucos agentes comunitários ou muitos atendimentos pode ter um índice baixo só pelo contexto em que trabalha. O KPI justo compara cada equipe com o índice esperado para o seu contexto, e só marca "abaixo" ou "acima" quando o intervalo de 95% exclui zero. Na tela Risco, é possível filtrar por distrito e por situação. Nesta base sintética, 152 equipes ficam abaixo do esperado e 180 acima.
>
> `[IMAGEM 4]`
>
> **5. Tudo registrado.** Cada teste fica guardado no MLflow, com os resultados e os modelos, para qualquer pessoa conferir como chegamos aos números. São 5 experimentos e 3 modelos registrados. Na área técnica do painel, a página Rastreio no MLflow compara os números da tela Risco com os do MLflow.
>
> **Um cuidado.** Os dados são sintéticos. Esses resultados provam a técnica, mas não dizem nada sobre o Recife de verdade. Como controle, geramos dados em que a equipe não influencia nada, e a nota do modelo caiu para 0,51: ele não inventa padrão onde não existe.

**Imagens:**

| # | Arquivo | Texto alternativo |
|---|---|---|
| 1 | `05b_risco_equipes_a_priorizar.png` | Tela Risco do painel com o controle de capacidade de apoio, a probabilidade mínima, os filtros de distrito, unidade e equipe, os indicadores de equipes em risco alto, o gráfico das 15 equipes de maior risco, a distribuição das probabilidades e a lista de equipes. |
| 2 | `05a_risco_indicadores_do_modelo.png` | Tela Risco do painel com o aviso de dado sintético e os indicadores do modelo: mês previsto, equipes em risco alto, nota no teste e controle negativo. |
| 3 | `05c_risco_qualidade_do_modelo.png` | Tela Risco do painel com a qualidade do modelo comparada com a regra simples da média histórica. |
| 4 | `05d_risco_kpi_justo.png` | Tela Risco do painel com o KPI justo: indicadores de equipes abaixo e acima do esperado e gráfico em que cada ponto é uma equipe, em vermelho abaixo do esperado, em cinza dentro do esperado e em verde acima do esperado. |

**Conferir:**
- O quadro "Em resumo" está no topo, e a seção "Como o ML funciona na prática" vem antes de "Sobre os dados".
- As 4 imagens estão na ordem da tabela, cada uma com texto alternativo, e todas são telas do painel.
- Os números batem com os das imagens e com os que já estão na página (0,964, 0,966 e 0,51). A tela Risco pode mostrar 0,962 no teste final porque é outro treino, e isso não é erro. Usar o 0,964 do texto.

---

## T2. Inferência Estatística

**Página:** **nova**, título `Inferência Estatística`.

**Posição no menu:** logo depois de Machine Learning.

**Ação:** criar a página com o subtítulo e o texto abaixo, e inserir as 4 imagens nos pontos indicados.

**Subtítulo (primeira linha):** `Podemos confiar nos números que o painel mostra?`

**Texto:**

> `[Título] O quê`
> É a parte do projeto que faz duas conferências. A primeira checa se os dados sintéticos se parecem com o Recife de verdade. A segunda mostra quanta confiança merece cada número do painel.
>
> `[Título] Por quê`
> Sem o dado real do prontuário, o painel roda sobre atendimentos criados por computador. Antes de tirar qualquer conclusão, é preciso saber se esses dados reproduzem a realidade conhecida: as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html), do IBGE. E mesmo com dados bons, uma taxa calculada com poucos atendimentos balança muito. Sem essa conferência, alguém poderia tomar como fato um número que é só sorte.
>
> `[Título] Quem`
> Quem lê os números do painel e quem avalia o trabalho, como o professor, que acompanha a conferência com o relatório dele. Foi construída pelo grupo, na disciplina de Inferência Estatística.
>
> `[Título] Onde`
> No painel, nas telas da área técnica: **Estatística**, **Validação** e **Conciliação**. O código que gera os dados e faz a conferência fica no repositório, na pasta de inferência.
>
> `[Título] Quando`
> A conferência roda sempre que alguém muda uma hipótese ou gera os dados de novo, e o resultado aparece na hora. Quando o dado real chegar, as mesmas medidas mostrarão quanto confiar nele.
>
> `[Título] Como`
> **1. Um único arquivo guarda todas as hipóteses.** Cada uma tem fonte e valor. Quem mudar um número vê na hora se os dados ainda batem.
>
> **2. Comparamos os dados gerados com a referência**, categoria por categoria (teste z e intervalo de Wilson) e variável por variável (qui-quadrado). Como a amostra é grande, qualquer diferença minúscula parece significativa. Por isso olhamos a diferença em pontos percentuais junto com o p-valor e adotamos uma tolerância prática.
>
> `[IMAGEM 1]`
>
> **3. Todo número leva a sua margem de erro.** Cada taxa mostrada tem intervalo de confiança de 95%. Quando o grupo tem menos de 30 atendimentos, a taxa aparece como "n insuficiente" e não entra em conclusão nenhuma.
>
> `[IMAGENS 3 e 4]`
>
> **4. Conciliamos com o relatório do professor**, colocando cada número dele ao lado do que obtivemos direto dos órgãos oficiais (IBGE e Dados Recife).
>
> `[IMAGEM 2]`
>
> **O resultado.** Dos 26 testes por categoria, um ficou fora da tolerância (deficiência auditiva, p-valor perto de 0,04). Era esperado: com 26 testes a 5%, já se espera cerca de 1 rejeição só por acaso. Ou seja, os dados reproduzem as referências, **mas só isso**: continuam sendo sintéticos, e nenhum número deles pode ser apresentado como estatística do Recife. Um cuidado extra: a PNS pesquisa adultos (18 anos ou mais), e a base sintética aplica essas proporções a quem tem 10 anos ou mais, como define a regra da Secretaria.
>
> `[Título] Quanto`
> 26 testes por categoria. Na conciliação com o relatório, são 40 números: 24 batem, 2 são diferenças conhecidas, 8 são de método, 4 vêm de publicações e 2 seguem em aberto. Taxas com menos de 30 atendimentos são marcadas na tela, e contagens abaixo de 10 são ocultadas na API. Custo zero.

**Imagens:**

| # | Arquivo | Texto alternativo |
|---|---|---|
| 1 | `08a_inferencia_validacao_por_categoria.png` | Tela Validação do painel: 26 testes por categoria, 1 fora da tolerância, com a diferença em pontos percentuais e o p-valor de cada categoria. |
| 2 | `08b_inferencia_conciliacao_com_o_relatorio.png` | Tela Conciliação do painel: 40 números do relatório do professor comparados com os obtidos dos órgãos, 24 batem, 2 diferenças conhecidas, 2 em aberto, 8 de método e 4 de publicações. |
| 3 | `06b_estatistica_distribuicao_e_boxplot.png` | Tela Estatística do painel com a distribuição da taxa de preenchimento das equipes e o boxplot por distrito. |
| 4 | `06d_estatistica_correlacao.png` | Tela Estatística do painel com a correlação entre dois indicadores de preenchimento das equipes. |

**Conferir:**
- A página tem as 7 seções (O quê, Por quê, Quem, Onde, Quando, Como, Quanto) e as 4 imagens com texto alternativo.
- A imagem 2 (Conciliação) já está montada **sem** o quadro "Perguntas para o professor", que trata do 1,8%. Não trocar por uma captura completa da tela.
- O link da PNS abre a página do IBGE.

---

## T3. Banco de Dados

**Página:** **nova**, título `Banco de Dados`.

**Posição no menu:** logo depois de Inferência Estatística.

**Ação:** criar a página com o subtítulo e o texto abaixo, e inserir as 2 imagens nos pontos indicados.

**Subtítulo (primeira linha):** `Como os dados são organizados, protegidos e atualizados?`

**Texto:**

> `[Título] O quê`
> É onde todas as informações do projeto ficam guardadas, organizadas e protegidas: as unidades de saúde, as equipes, os atendimentos, os usuários do painel e os resultados do modelo. Também faz parte desta área o caminho por onde os dados entram: a atualização mensal dos dados públicos e a importação dos dados reais do prontuário.
>
> `[Título] Por quê`
> O painel precisa de uma base confiável e segura. Os dados falam de raça, orientação sexual e deficiência, então são sensíveis, e as regras de proteção ficam **dentro do próprio banco**. Assim elas valem para qualquer sistema que se conecte, e não dependem de cada tela lembrar de cumpri-las. Além disso, hoje usamos dados criados por computador e amanhã usaremos os reais, e a troca não pode quebrar nada.
>
> `[Título] Quem`
> O painel, a API e o modelo de Machine Learning usam o banco, cada um com o seu próprio acesso. O administrador importa os dados reais, e o administrador geral cuida dos usuários. Foi construído pelo grupo, na disciplina de Banco de Dados.
>
> `[Título] Onde`
> Na nuvem, no Neon (PostgreSQL). O código que cria e mantém o banco fica no repositório.
>
> `[Título] Quando`
> Os dados públicos são atualizados todo dia 5 do mês e conferidos toda segunda-feira, para avisar se algum ficou desatualizado. Cada mudança no banco vira um novo passo numerado, e os passos já aplicados nunca são editados. Os dados reais do PEC entram quando a Secretaria os liberar.
>
> `[Título] Como`
> **1. Três fontes com o mesmo formato.** A fonte pública (cadastro de unidades e equipes), a de dados estatísticos (atendimentos sintéticos) e a do PEC (dado real). Como as três têm o mesmo formato, o painel não precisa saber de qual está lendo, e trocar a fonte é só escolher no menu.
>
> **2. O painel só lê "vitrines".** Ele não mexe nas tabelas diretamente, e sim em visões prontas, que garantem um contrato estável com o resto do sistema. Há uma área separada para a aplicação, com usuários, perfis, registros de importação, resultados do modelo e chaves da API.
>
> **3. Proteção dentro do banco.** Orientação sexual e identidade de gênero de menores de 10 anos são apagadas automaticamente. Mudanças importantes ficam registradas para auditoria. O último administrador geral não pode ser removido. Quem só lê não escreve, e quem importa escreve só o que a importação precisa.
>
> **4. Importação segura do PEC.** O arquivo é validado primeiro, com erro apontado por linha e coluna. Só depois o administrador publica. Tudo entra ou nada muda, o mesmo arquivo nunca entra duas vezes, e um lote publicado pode ser revertido, sem apagar nada.
>
> `[IMAGEM 1]`
>
> **5. Dados públicos conferidos antes de entrar.** Se um arquivo vier vazio, quebrado ou com queda de mais de 10% de registros, ele é rejeitado e o anterior continua valendo.
>
> **6. Gestão didática dos dados estatísticos.** Para a disciplina, o administrador geral consegue criar, editar e excluir registros dos dados estatísticos, com funções, procedimentos e gatilhos do banco, e tudo fica no registro de auditoria. Os dados reais não podem ser editados ali.
>
> `[IMAGEM 2]`
>
> `[Título] Quanto`
> 4 áreas (fonte pública, estatística, PEC e aplicação) e 19 passos de migração até hoje. 415 equipes reais do CNES e cerca de 54 mil atendimentos sintéticos. A atualização cobre 8 conjuntos de dados públicos. O cadastro de unidades (CNES) pode ficar até 45 dias sem atualizar, e o Censo e o Dados Recife até 365. Custo zero: o plano gratuito do Neon dá 1 GB e até 10 cópias de teste.

**Imagens:**

| # | Arquivo | Texto alternativo |
|---|---|---|
| 1 | `09a_banco_importacao_do_pec.png` | Tela Importar dados do painel: aviso de que o arquivo deve ser desidentificado, guia das colunas e envio do arquivo CSV com validação. |
| 2 | `09b_banco_gestao_de_dados.png` | Tela Gestão de dados do painel: cadastros de unidades, equipes, pessoas e atendimentos com criar, editar e excluir, só para o administrador geral. |

**Conferir:**
- A página tem as 7 seções e as 2 imagens com texto alternativo.
- A imagem 2 foi cortada para **não mostrar a lista de lotes**, que tem e-mails. Não trocar por uma captura completa da tela. O texto "200MB per file" dessa imagem é do componente de envio do navegador, e não é o assunto dela.
- "Administrador geral" é o mesmo nome usado na página A aplicação completa.

---

## T4. Cloud

**Página:** **nova**, título `Cloud`.

**Posição no menu:** logo depois de Banco de Dados.

**Ação:** criar a página com o subtítulo e o texto abaixo, sem imagens (a aplicação não tem tela sobre a nuvem, e o Render e o Neon mostram dados da conta).

**Subtítulo (primeira linha):** `Onde cada peça roda e como o código chega ao ar?`

**Texto:**

> `[Título] O quê`
> É tudo o que faz o projeto sair do computador de quem o criou e ficar acessível com segurança na internet: o painel, a API, o site do cliente, o servidor que guarda os experimentos de Machine Learning (MLflow) e o banco de dados. Também faz parte o caminho que leva uma alteração do código até o ar, com testes automáticos no meio.
>
> `[Título] Por quê`
> Um painel que só roda no computador de uma pessoa não serve à Secretaria. Ao mesmo tempo, os dados são sensíveis, e a publicação precisa garantir que só pessoas autorizadas entrem e que ninguém publique uma alteração quebrada. Por isso o caminho até o ar é automatizado e passa por testes antes de qualquer mudança valer.
>
> `[Título] Quem`
> Quem acessa o painel, a API e o site são sempre pessoas autorizadas. O acesso ao painel é por login Google, e cada pessoa vê só o que o seu perfil permite. A parte de Cloud e Infraestrutura é de responsabilidade de **Lucas Barreto Rodrigues de Barros** e **Pedro Soares Pereira**, com o apoio do grupo. Mudanças que tocam o banco de produção são feitas pelo dono do banco, e cada uma fica registrada.
>
> `[Título] Onde`
> **Render:** hospeda o painel, a API, o site do cliente e o MLflow. Cada um é um serviço separado, descrito em um único arquivo de configuração.
> **Neon:** hospeda o banco de dados.
> **GitHub:** guarda o código e roda os testes automáticos e as rotinas agendadas (GitHub Actions).
> **Docker:** cada serviço é empacotado numa "caixa" (imagem Docker), que se comporta igual no computador de quem desenvolve e na nuvem.
>
> `[Título] Quando`
> A cada alteração, os testes automáticos rodam, e só com todos verdes a alteração pode entrar na versão principal. Depois da aprovação, o Render publica os serviços de novo, sozinho, em 3 a 5 minutos. Todo dia 5 do mês os dados públicos são atualizados, e toda segunda-feira uma rotina confere se algum ficou desatualizado.
>
> `[Título] Como`
> **1.** Alguém altera o código numa cópia (branch) e abre um pedido de revisão (pull request).
> **2.** Os testes automáticos rodam, inclusive os de banco de dados, num banco de teste separado da produção.
> **3.** Com tudo verde e a autorização de quem coordena, a alteração entra na versão principal.
> **4.** O Render percebe a mudança e publica os serviços de novo.
>
> Algumas decisões de segurança merecem destaque. O painel publicado **nunca recebe a senha de dono do banco**: usa contas só de leitura e de importação, e o sistema se recusa a subir se encontrar a senha de dono. As senhas e chaves nunca ficam no código. O site do cliente conversa apenas com a API, e nunca com o banco. E o MLflow é só uma ferramenta de consulta: se ele estiver dormindo, o painel continua funcionando.
>
> `[Título] Quanto`
> 4 serviços no Render (painel, API, site e MLflow), mais o banco no Neon. De 3 a 5 minutos entre aprovar uma alteração e vê-la no ar. Custo zero, porque tudo usa planos gratuitos. O limite do plano gratuito é que os serviços "dormem" quando ninguém os usa: a primeira visita depois disso leva cerca de 1 minuto para acordar, e isso não é erro.

**Imagens:** nenhuma.

**Conferir:**
- A página tem as 7 seções e nenhuma imagem.
- Os nomes e o papel de Lucas e Pedro são iguais aos da página Equipe.
- Não há endereços dos serviços nem imagens de telas do Render ou do Neon (têm dados da conta).

---

## T5. A aplicação completa

**Página:** `/sobre-o-projeto/a-aplicação-completa` (já existe).

**Posição:** no **final da seção "Onde o sistema roda"**, que já existe.

**Ação:** acrescentar **uma frase**, sem alterar o resto da seção. Fazer **só depois** de T2, T3 e T4.

**Texto:**

> A nuvem, o banco de dados e a inferência estatística têm página própria no menu: Cloud, Banco de Dados e Inferência Estatística.

**Imagens:** nenhuma.

**Conferir:**
- A frase aparece **uma única vez**, e os três nomes batem com os do menu.
- A seção "Onde o sistema roda" não foi reescrita nem duplicada.

---

## T6. Mapa de Empatia e Personas

**Página:** `/mapa-de-empatia-e-personas` (já existe).

**Tipo:** acrescentar um texto que liga as **três personas** ao sistema. As imagens dos mapas **não mudam**.

**As três personas e o seu lugar no sistema** (decisão do grupo):

| Persona | Quem é | No sistema |
|---|---|---|
| **Camila** | Gestora | **Administradora geral**: decide quem tem acesso ao painel, responde pelos dados e pela área técnica, acompanha o painel e decide onde começar a capacitação |
| **Rafael** | Técnico de dados | **Administrador**: importa os dados do PEC, que trazem os registros feitos pela Josiane (valida, publica ou desfaz), e usa o painel para montar a lista de equipes a apoiar |
| **Josiane** | Profissional da Equipe de Saúde da Família | **Não usa o painel.** É quem registra os dados no atendimento; o sistema mede o preenchimento **da equipe** dela para levar capacitação, **nunca a avalia individualmente** |

**Ação:**
1. Conferir se a página tem os **três** mapas: Camila, Rafael e Josiane. Se faltar o da Josiane, inserir a imagem dela (o grupo já a tem) depois dos outros dois.
2. Colar o texto abaixo **acima das imagens**.
3. Colocar o texto alternativo em cada imagem (tabela abaixo).

**Texto (acima das imagens):**

> Os mapas de empatia foram feitos para as três pessoas que o EquiDados atende, e cada uma tem um lugar no sistema.
>
> **Camila, a gestora,** é a **administradora geral**: decide quem tem acesso ao painel e responde pelos dados, que são sigilosos, e pela área técnica. Acompanha o painel e, com a lista que o Rafael prepara, decide onde começar a capacitação.
>
> **Rafael, o técnico de dados,** é o **administrador**: importa os dados do prontuário eletrônico, que trazem o que a Josiane registra em cada atendimento. Cada arquivo passa por validações antes de entrar, e uma importação errada pode ser desfeita. Depois, ele usa o painel para ver onde o preenchimento está baixo e monta a lista de equipes que mais precisam de apoio.
>
> **Josiane, a profissional da Equipe de Saúde da Família,** não tem acesso ao painel, por decisão do projeto: é ela quem pergunta e registra raça/cor, deficiência, orientação sexual e identidade de gênero no atendimento. Ela sente que o tempo de consulta é curto, tem insegurança para fazer perguntas sensíveis e não recebe retorno sobre o que registra. O EquiDados olha sempre para a **equipe**, nunca para a pessoa: serve para levar orientação prática a quem mais precisa, e não para cobrar ou ranquear profissionais. O que ela registra chega ao sistema pela importação do Rafael, e o retorno volta para ela pela capacitação que a Camila prioriza para a equipe e pelo site do projeto, que mostra os números agregados.

**Imagens:** as que já existem, mais a da Josiane se ainda não estiver na página.

| Imagem | Texto alternativo |
|---|---|
| Camila | Mapa de empatia da persona Camila, gestora, administradora geral do sistema: o que pensa e sente, vê, ouve, fala e faz, suas dores e necessidades. |
| Rafael | Mapa de empatia da persona Rafael, técnico de dados, administrador que importa os dados do prontuário: o que pensa e sente, vê, ouve, fala e faz, suas dores e necessidades. |
| Josiane | Mapa de empatia da persona Josiane, profissional da Equipe de Saúde da Família: sente que a consulta é curta e tem insegurança com perguntas sensíveis; ouve a orientação de preencher tudo, sem orientação de como perguntar; dores: falta de tempo, de orientação prática e de retorno; necessidades: orientação clara sobre a importância e a forma de coletar os dados e retorno real para o público atendido. |

**Conferir:**
- A página tem os três mapas (Camila, Rafael e Josiane), cada um com texto alternativo.
- O texto diz que a Josiane **não tem acesso ao painel** e que o sistema **não avalia profissionais**.
- Camila aparece como **administradora geral** e Rafael como **administrador** (importação), nunca o contrário.
- O caminho do dado está claro: Josiane registra, Rafael importa, Camila decide a capacitação, e o retorno volta para a equipe da Josiane.
- Se o mapa da Camila ou do Rafael tiver algo que contradiga o papel (por exemplo, Camila "importando arquivos" ou Rafael "liberando acessos"), **parar e avisar**: o mapa precisa de ajuste antes de publicar.

---

## T7. Benchmarking

**Página:** `/benchmarking` (já existe).

**Tipo:** conferência feita **por uma pessoa do grupo**. A leitura automática não valida o conteúdo das publicações externas.

**Situação hoje:** a página compara o Painel e-SUS APS (Ministério da Saúde/SISAPS), os estudos de ML RIDDLE e STEER, um estudo do medRxiv e painéis estaduais e municipais (Ponta Porã, CIAS/MG, Observatório UFMS). A síntese diz que nenhum junta as três populações-alvo e que nenhum usa modelo preditivo de risco de não preenchimento.

**Ação:** conferir, uma a uma, se:
1. os **links** abrem e levam ao conteúdo citado;
2. os **nomes e as datas** das publicações estão corretos;
3. a **síntese** ainda vale. Se algum benchmark novo juntar as três populações ou usar modelo preditivo, ajustar a frase.

**Texto:** nenhum. **Não alterar nada sem conferir a fonte.**

**Imagens:** nenhuma.

**Conferir:** todos os links funcionam e a síntese continua verdadeira.

---

## T8. Dashboards → Aplicação

**Página:** `/dashboards` (já existe). O endereço pode continuar o mesmo; muda o **nome** da página no menu e no título.

**Por quê:** a página hoje mistura o protótipo (dados fictícios) com o painel final. O protótipo já está na página Wireframes, e esta página passa a mostrar **só a aplicação entregue**. Não confundir com a subpágina "A aplicação completa", de Sobre o Projeto, que explica a arquitetura e não muda aqui.

**Ação:**
1. **Renomear** a página de `Dashboards` para `Aplicação` (Páginas › ⋮ › Propriedades › Nome) e trocar o título no topo da página para `Aplicação`. Não mover a página.
2. Trocar a chamada abaixo do banner, "Conheça os nossos Dashboards", por **"Conheça a aplicação EquiDados"**. A imagem do banner fica.
3. **Apagar** a seção "Onde começamos: o protótipo" inteira: o texto e as 5 imagens (Indicadores de Preenchimento, os dois Mapas de Concentração, Ranking de Equipes e Inconsistências no Registro de Orientação Sexual).
4. Trocar o título "Onde estamos: o painel final" por **`O que a aplicação mostra`** e o texto dele pelo texto abaixo.
5. Nas subseções por tela, fazer as trocas de imagem da tabela "Imagens" e ajustar os textos de Equidade e qualidade, Equipes e Risco.
6. No fim da página, acrescentar a seção **`Quem acessa o quê`**.

**Texto de abertura (abaixo de `O que a aplicação mostra`):**

> O EquiDados é um painel web com login Google. Cada pessoa vê só o que o seu perfil permite, e o foco é sempre a **equipe** de Saúde da Família: o sistema nunca avalia pessoas nem faz ranking de profissionais. As imagens abaixo usam **dados sintéticos** (fonte "Dados estatísticos"): mostram como a aplicação funciona, mas os números não representam o Recife. Quando o dado real do prontuário (PEC) for importado, as mesmas telas passam a mostrar a realidade.

**Textos por tela** (uma frase abaixo do subtítulo; as subseções Filtro de período, Visão geral, Mapas e Estatística mantêm o texto atual):

> **Equidade e qualidade.** Mostra em quantos atendimentos cada campo foi perguntado (raça/cor, deficiência, orientação sexual e identidade de gênero), por distrito e mês, e compara a raça/cor registrada com o Censo 2022.
>
> **Equipes.** Mostra quantas equipes estão em cada faixa de preenchimento (baixa, moderada e alta) e o ranking das que mais precisam de apoio. O "mínimo de atendimentos" é um filtro: equipes com poucos atendimentos no período ficam fora, porque a taxa delas é instável.
>
> **Risco (Machine Learning).** Indica as equipes com maior chance de baixo preenchimento no mês seguinte. Quem planeja define quantas equipes consegue apoiar, e a tela mostra também a qualidade do modelo e o KPI justo, que compara cada equipe com o esperado para o seu contexto.

**Seção nova no fim (título `Quem acessa o quê`):**

> - **Analista:** as 5 telas do painel (Visão geral, Equidade e qualidade, Mapas, Equipes e Risco).
> - **Administrador:** também importa os dados do prontuário (Importar dados), com validação antes de publicar e a opção de desfazer.
> - **Administrador geral:** também cadastra usuários e cuida dos dados e da área técnica (Estatística, Metodologia, Assistente, Consultas, Validação, Conciliação e Rastreio no MLflow).
>
> As personas Camila (administradora geral) e Rafael (administrador) estão na página Mapa de Empatia e Personas.

**Imagens** (arquivos em `docs/site/prints/`; manter as que não estão na tabela):

| Subseção | Arquivo | O que fazer | Texto alternativo |
|---|---|---|---|
| Equidade e qualidade | `03a_equidade_taxa_de_pergunta.png` | **Trocar** pela nova | Tela Equidade e qualidade: taxa de pergunta de raça/cor, deficiência, orientação sexual e identidade de gênero, e a recusa em informar orientação e gênero entre os perguntados. |
| Equidade e qualidade | imagem "Quem pergunta: por tipo de profissional" (ACS, enfermeiro, médico) | **Apagar** | |
| Equidade e qualidade | `03c_equidade_por_distrito_mapa_e_tabela.png` | **Trocar** pela nova | Tela Equidade e qualidade: taxa de pergunta por distrito sanitário, no mapa e na tabela, com intervalo de confiança. |
| Equidade e qualidade | `03d_equidade_raca_cor_ao_lado_do_censo.png` | **Trocar** pela nova | Tela Equidade e qualidade: raça/cor registrada em cada distrito, ao lado da proporção do Censo 2022. |
| Equidade e qualidade | `03e_equidade_evolucao_mensal.png` | **Trocar** pela nova | Tela Equidade e qualidade: evolução mensal da taxa de pergunta dos quatro campos. |
| Equidade e qualidade | imagem "Evolução mensal comparando ACS, enfermeiro e médico" | **Apagar** | |
| Equipes | `04a_equipes_filtros_e_faixas.png` | **Trocar** pela nova | Tela Equipes: filtros de período, distrito, unidade, equipe, faixa e mínimo de atendimentos, e a quantidade de equipes em cada faixa de preenchimento. |
| Equipes | `04b_equipes_ranking.png` | **Trocar** pela nova | Tela Equipes: ranking das equipes com menor preenchimento, para priorizar apoio. |
| Equipes | `04c_equipes_com_periodo.png` | **Trocar** pela nova | Tela Equipes com o período dos últimos 90 dias aplicado: as quantidades mudam com o período. |
| Risco (Machine Learning) | `05d_risco_kpi_justo.png` | **Acrescentar** depois da última imagem de Risco | Tela Risco: KPI justo, com as equipes abaixo, dentro e acima do esperado para o seu contexto. |
| Estatística (área técnica) | `06d_estatistica_correlacao.png` | **Trocar** pela nova | Tela Estatística: correlação entre o preenchimento de deficiência e o de raça/cor nas equipes, e a matriz de correlação. |

Para trocar uma imagem: clicar nela › ⋮ › **Substituir imagem** › Enviar, e depois colocar o texto alternativo. Assim a posição e o tamanho continuam os mesmos.

**Conferir:**
- O menu mostra **Aplicação** no lugar de Dashboards, na mesma posição, e o título da página é Aplicação.
- A seção do protótipo sumiu, e o protótipo continua na página Wireframes.
- A página não tem nenhuma imagem ou texto com **ACS, enfermeiro ou médico** comparados (o dado de profissional não tem base real).
- A palavra "Dashboards" não aparece mais na página.
- A página tem 23 imagens, além do banner, todas telas do painel e com texto alternativo.

---

## T9. Ciclo de Vida e Wireframes: ligar à página Aplicação

**Páginas:** `/ciclo-de-vida-do-projeto` e `/wireframes` (já existem). Fazer **depois** de T8.

**Ação no Ciclo de Vida (a linha do tempo do projeto):**
1. Na **Fase 3: Desenvolvimento**, no fim da lista "O que aconteceu", acrescentar o item:
   > - A **aplicação EquiDados** reúne tudo em um painel com login: as 5 telas para quem acompanha, a importação do PEC para o administrador e a área técnica para o administrador geral. Veja a página Aplicação.
2. Ainda na Fase 3, nos **Entregáveis**, trocar "painel" por **"a aplicação (painel)"**.
3. Uniformizar "Concluída" na Fase 5 para **"concluída"**, como nas Fases 3 e 4.

**Ação nos Wireframes:**
1. Usar Ctrl+F por `Dashboards`. Onde a página disser "Veja a página Dashboards", trocar por **"Veja a página Aplicação"**.
2. Não mexer nas imagens dos wireframes.

**Texto:** só os trechos acima.

**Imagens:** nenhuma.

**Conferir:**
- A Fase 3 cita a página Aplicação uma única vez.
- Nenhuma página do site cita mais "página Dashboards" (Ctrl+F em Ciclo de Vida, Wireframes, Sobre o Projeto e A aplicação completa).

---

## Verificação final (conferir lendo o site publicado)

- O menu tem **3 páginas novas** (Inferência Estatística, Banco de Dados e Cloud), logo depois de Machine Learning, e **Aplicação** no lugar de Dashboards. As demais páginas estão intactas e na mesma ordem.
- Machine Learning tem o quadro "Em resumo" no topo e a seção "Como o ML funciona na prática" antes de "Sobre os dados".
- Cada página nova tem as 7 seções (O quê, Por quê, Quem, Onde, Quando, Como, Quanto), e todas as imagens têm texto alternativo.
- A página Cloud cita Lucas e Pedro com o mesmo papel da página Equipe.
- A frase de ligação aparece uma única vez em A aplicação completa.
- O número **1,8%** não aparece em nenhuma página.
- Nenhuma imagem mostra e-mail, nome de pessoa ou endereço de acesso, e nenhuma página tem `onrender.com`.
- O link do GitHub na página Links continua o mesmo.
- Cores, fontes e estilo de título iguais aos das páginas vizinhas.
- Todos os textos dizem que os dados são sintéticos e não representam o Recife.
- Nenhuma página compara ACS, enfermeiro e médico, e o MLflow aparece como página da área técnica (Rastreio no MLflow), não como parte da tela Risco.
- O Mapa de Empatia liga Camila à administração geral, Rafael à administração e diz que a Josiane não tem acesso ao painel.

## Rollback

Se algo sair errado, voltar à versão anotada no Histórico de versões ou restaurar o site duplicado no backup. Se o menu ficar fora de ordem ou uma página existente sumir, **parar e avisar**.

## Quadro de controle

| Tarefa | Responsável | Data e hora | Situação |
|---|---|---|---|
| Backup | | | |
| T1 Machine Learning | | | |
| T2 Inferência Estatística | | | |
| T3 Banco de Dados | | | |
| T4 Cloud | | | |
| T5 A aplicação completa | | | |
| T6 Mapa de Empatia | | | |
| T7 Benchmarking | | | |
| T8 Aplicação | | | |
| T9 Ciclo de Vida e Wireframes | | | |
| Verificação final | | | |
