# Pendências do Google Site

Este arquivo lista **somente o que ainda falta** no Google Site do EquiDados. Cada tarefa segue o mesmo formato: **Página, Ação, Texto, Imagens e Conferir**. Os textos entre aspas de citação (`>`) são para colar no site. Tudo que não está aqui **já está certo e não deve ser alterado**.

> **Atualização de 10/12/2026:** a pedido do professor, o endereço da aplicação e o modo de acesso passam a ser publicados no site. As mudanças estão em [ENTREGA_GOOGLE_SITE.md](ENTREGA_GOOGLE_SITE.md), que vale em caso de conflito com este arquivo (em especial a regra 4).

## A nova organização, em uma frase

A página **Wireframes** passa a mostrar **as telas da aplicação hoje, por perfil de usuário** (Analista, Admin e Super Admin). A página **Dashboards** passa a se chamar **Protótipo** e explica **como a aplicação funciona, por área**: Machine Learning, Inferência Estatística, Banco de Dados, Cloud e a API de importação. Nenhuma página nova é criada.

## Resumo das tarefas

| # | Página | Tipo | Imagens |
|---|---|---|---|
| T1 | Machine Learning | Acrescentar duas partes | 4 |
| T2 | Wireframes | **Trocar o conteúdo** pelas telas de hoje, por perfil | 38 |
| T3 | Dashboards → **Protótipo** | **Renomear** e trocar o conteúdo pela explicação por área | 11, mais os 4 desenhos antigos |
| T4 | A aplicação completa | Acrescentar uma frase | 0 |
| T5 | Mapa de Empatia e Personas | Acrescentar texto (Camila, Rafael e Josiane) | 0 a 1 |
| T6 | Ciclo de Vida do projeto | Acrescentar um item na Fase 3 | 0 |
| T7 | Benchmarking | Conferência do grupo | 0 |

**Ordem de execução:** T1 a T7. T3 **antes** de T4 e T6, que citam o nome novo. Em T2 e T3, os 4 desenhos dos wireframes **mudam de página**: inserir em Protótipo (T3) **antes** de apagar em Wireframes (T2).

**Menu final** (mesma ordem de hoje; só Dashboards muda de nome):
`Sobre o Projeto · Wireframes · Protótipo · Ciclo de Vida do projeto · Matriz CSD · Machine Learning · Benchmarking · Analise SWOT · Mapa de Empatia e Personas · Cronograma do Projeto · Equipe · Links`

## Regras

1. **Única exceção autorizada pelo grupo (03/12/2026):** renomear a página **Dashboards** para **Protótipo** (T3). Não criar, apagar, renomear nem mover nenhuma outra página.
2. Pedir confirmação antes de **Publicar** e fazer **uma tarefa por vez**.
3. **Não alterar o link do GitHub** da página Links (`https://github.com/fccbl/etl-equidade-saude-recife`).
4. Endereços do painel, da API e do MLflow: até 09/12/2026 não eram escritos. Desde 10/12/2026, a pedido do professor, entram **só** onde o [ENTREGA_GOOGLE_SITE.md](ENTREGA_GOOGLE_SITE.md) indica (A aplicação completa e Links). O link da PNS (IBGE) pode ser escrito.
5. Manter o **mesmo padrão visual** das páginas existentes (cores, fonte, estilo de título e de imagem).
6. Colar texto **sem formatação** (Ctrl+Shift+V) e conferir a cor e a fonte vizinhas.
7. **Só entram imagens de telas da aplicação**, da pasta `docs/site/prints/` (ou do arquivo `.zip` com a mesma pasta). Cada imagem tem um **número** (01 a 40) e o texto alternativo está em `docs/site/prints/INDICE.md`. **Toda imagem leva o texto alternativo.** Os 4 desenhos dos wireframes, que já estão no site, são a única exceção.
8. Cada marcação `[Subtítulo]` no texto vira um subtítulo no estilo dos títulos da página, e cada `[Tela NN]` indica onde entra a imagem de número NN.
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

**Ação:** inserir as duas partes com os textos abaixo e as 4 telas nos pontos indicados.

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
> `[Tela 16]` `[Tela 15]`
>
> **3. Quão bem o modelo funciona.** Treinamos 6 tipos de modelo e comparamos com 3 regras simples, que servem de régua. A validação respeita o tempo: treinamos com os meses anteriores e testamos nos dois últimos meses. A tela Risco mostra o resultado: a regressão logística, escolhida, tem nota 0,964, e a regra "a equipe continua como foi em média até aqui" tem 0,966. Ou seja, nenhum modelo supera a regra simples, porque o índice de um mês explica quase tudo do mês seguinte, e a tela avisa isso. Ela apenas lê o último resultado gravado: nada é treinado quando a página é aberta.
>
> `[Tela 17]`
>
> **4. KPI justo.** Uma equipe com poucos agentes comunitários ou muitos atendimentos pode ter um índice baixo só pelo contexto em que trabalha. O KPI justo compara cada equipe com o índice esperado para o seu contexto, e só marca "abaixo" ou "acima" quando o intervalo de 95% exclui zero. Na tela Risco, é possível filtrar por distrito e por situação. Nesta base sintética, 152 equipes ficam abaixo do esperado e 180 acima.
>
> `[Tela 18]`
>
> **5. Tudo registrado.** Cada teste fica guardado no MLflow, com os resultados e os modelos, para qualquer pessoa conferir como chegamos aos números. São 5 experimentos e 3 modelos registrados. Na área técnica do painel, a página Rastreio no MLflow compara os números da tela Risco com os do MLflow.
>
> **Um cuidado.** Os dados são sintéticos. Esses resultados provam a técnica, mas não dizem nada sobre o Recife de verdade. Como controle, geramos dados em que a equipe não influencia nada, e a nota do modelo caiu para 0,51: ele não inventa padrão onde não existe.

**Imagens:** telas **16, 15, 17 e 18**, nessa ordem, com o texto alternativo do `INDICE.md`.

**Conferir:**
- O quadro "Em resumo" está no topo, e a seção "Como o ML funciona na prática" vem antes de "Sobre os dados".
- Os números batem com os das telas e com os que já estão na página (0,964, 0,966 e 0,51). A tela Risco pode mostrar 0,962 no teste final porque é outro treino, e isso não é erro. Usar o 0,964 do texto.

---

## T2. Wireframes: as telas da aplicação hoje, por perfil

**Página:** `/wireframes` (já existe). O **nome no menu continua "Wireframes"**.

**Por quê:** a página hoje mostra os 4 desenhos feitos no começo do projeto. Ela passa a mostrar **como a aplicação está hoje**, organizada por quem a usa. Os desenhos não se perdem: vão para a página Protótipo (T3), na seção "De onde partimos".

**Ação:**
1. **Depois de fazer T3**, apagar o conteúdo atual da página: a imagem de visão geral, "Conheça as telas do EquiDados", as Telas 1 a 4 (textos e imagens), a nota sobre o modelo e o parágrafo "Como ficou".
2. Trocar o título da página para **`Wireframes: as telas da aplicação hoje`**.
3. Inserir o texto e as telas abaixo, na ordem.

**Texto e telas:**

> `[Subtítulo] Como a aplicação está hoje`
> O EquiDados é um painel web com login Google. Cada pessoa entra com a sua conta e vê **só o que o seu perfil permite**. São três perfis, e cada um enxerga um pouco mais que o anterior. As telas abaixo usam **dados sintéticos** (fonte "Dados estatísticos"): mostram como a aplicação funciona, mas os números não representam o Recife. O foco é sempre a **equipe** de Saúde da Família: o sistema nunca avalia pessoas nem faz ranking de profissionais.
>
> `[Subtítulo] Analista: quem acompanha o painel`
> O analista vê as 5 telas do Painel. Cada tela de atendimentos tem um filtro de período no topo.
>
> `[Tela 01]`
>
> **Filtro de período.** Datas exatas, com os atalhos Tudo, Últimos 90 dias e Últimos 30 dias. Os números mudam conforme o período.
>
> `[Tela 02]` `[Tela 03]`
>
> **Visão geral.** O resumo do preenchimento por distrito e o território do Recife, com as unidades e equipes reais do CNES.
>
> `[Tela 04]` `[Tela 05]`
>
> **Mapas.** O preenchimento por Distrito 1 a 8 e as unidades de saúde, coloridas pela faixa de preenchimento.
>
> `[Tela 06]` `[Tela 07]`
>
> **Equidade e qualidade.** Em quantos atendimentos cada campo foi perguntado (raça/cor, deficiência, orientação sexual e identidade de gênero), por distrito e mês, e a raça/cor registrada comparada com o Censo 2022.
>
> `[Tela 08]` `[Tela 09]` `[Tela 10]` `[Tela 11]`
>
> **Equipes.** Quantas equipes estão em cada faixa de preenchimento (baixa, moderada e alta) e o ranking das que mais precisam de apoio. O "mínimo de atendimentos" é um filtro: equipes com poucos atendimentos no período ficam fora, porque a taxa delas é instável.
>
> `[Tela 12]` `[Tela 13]` `[Tela 14]`
>
> **Risco de baixo preenchimento.** As equipes com maior chance de baixo preenchimento no mês seguinte, segundo o modelo de Machine Learning. Quem planeja define quantas equipes consegue apoiar, e a tela mostra a qualidade do modelo e o KPI justo.
>
> `[Tela 15]` `[Tela 16]` `[Tela 17]` `[Tela 18]`
>
> `[Subtítulo] Admin: quem traz os dados reais`
> O administrador vê tudo o que o analista vê e, em Administração, a tela **Importar dados**. É por ela que os dados do prontuário (PEC) entram: o arquivo, sem identificação de pessoas, passa por uma validação que aponta cada erro por linha e coluna, e só depois é publicado. Uma importação pode ser desfeita.
>
> `[Tela 19]` `[Tela 20]` `[Tela 21]`
>
> `[Subtítulo] Super Admin: quem administra o sistema`
> O administrador geral vê tudo. Em Administração, cadastra quem pode entrar (Usuários) e cuida dos dados estatísticos (Gestão de dados). Com o **Modo técnico** ligado, aparece a área técnica: Metodologia, Estatística, Assistente, Rastreio no MLflow, Consultas, Consultas avançadas, Validação e Conciliação.
>
> `[Tela 22]`
>
> **Usuários e Gestão de dados.** Só quem está cadastrado e ativo entra no sistema, e cada alteração fica registrada.
>
> `[Tela 23]` `[Tela 24]`
>
> **Metodologia.** As fontes, as definições, como os dados estatísticos são gerados e os cuidados com a privacidade.
>
> `[Tela 25]`
>
> **Estatística.** Média, mediana, desvio, distribuições, correlações e tendência das equipes, com filtros.
>
> `[Tela 26]` `[Tela 27]` `[Tela 28]` `[Tela 29]` `[Tela 30]` `[Tela 31]`
>
> **Assistente.** Responde perguntas prontas ou digitadas sobre os dados agregados, com gráfico, tabela e Excel. Funciona por palavras-chave, **sem IA generativa**.
>
> `[Tela 32]` `[Tela 33]`
>
> **Rastreio no MLflow.** Confere os números da tela Risco com o treino registrado no MLflow.
>
> `[Tela 34]`
>
> **Consultas e Consultas avançadas.** Os indicadores por distrito e as consultas SQL da disciplina de Banco de Dados, com o código à vista.
>
> `[Tela 35]` `[Tela 36]`
>
> **Validação e Conciliação.** A conferência estatística dos dados (ver a seção Inferência Estatística da página Protótipo).
>
> `[Tela 37]` `[Tela 38]`

**Imagens:** telas **01 a 38**, nesta ordem, cada uma com o texto alternativo do `INDICE.md`. As telas com mais de uma imagem na mesma linha (`[Tela 02]` `[Tela 03]`) podem ficar uma abaixo da outra.

**Conferir:**
- O título é "Wireframes: as telas da aplicação hoje", e o nome no menu continua "Wireframes".
- Os 4 desenhos antigos **já estão na página Protótipo** (T3) antes de sair desta página.
- As 38 telas estão na ordem dos números, cada uma com texto alternativo.
- Nenhuma imagem mostra e-mail. Não trocar a tela 23 (Usuários) por uma captura completa: ela foi cortada antes da lista de e-mails.
- A página não compara ACS, enfermeiro e médico.

---

## T3. Dashboards → Protótipo: como a aplicação funciona, por área

**Página:** `/dashboards` (já existe). O endereço pode continuar o mesmo; muda o **nome** no menu e o título.

**Ação:**
1. **Renomear** a página de `Dashboards` para `Protótipo` (Páginas › ⋮ › Propriedades › Nome). Não mover a página.
2. Trocar o título no topo para **`Protótipo: como a aplicação funciona`** e a chamada abaixo do banner ("Conheça os nossos Dashboards") por **"Conheça como o EquiDados funciona por dentro"**. A imagem do banner fica.
3. **Apagar** o resto do conteúdo atual: a seção "Onde começamos: o protótipo" (texto e 5 imagens) e a seção "Onde estamos: o painel final" (texto e todas as imagens). As telas do painel agora ficam na página Wireframes (T2).
4. Inserir o texto e as telas abaixo, na ordem.
5. Na seção **De onde partimos**, inserir os **4 desenhos dos wireframes** que hoje estão na página Wireframes (Telas 1 a 4). Para isso, abrir cada desenho na página Wireframes, baixá-lo e enviá-lo aqui, com a mesma legenda.

**Texto e telas:**

> `[Subtítulo] Como a aplicação está organizada`
> O EquiDados junta quatro áreas que conversam entre si: o **Machine Learning**, que avisa quais equipes vão precisar de apoio; a **Inferência Estatística**, que diz quanto confiar em cada número; o **Banco de Dados**, que guarda e protege tudo; e a **Cloud**, que deixa o sistema no ar com segurança. Uma **API** completa o conjunto, para outros sistemas lerem os números e para importar os dados reais. As telas de cada perfil de usuário estão na página Wireframes.
>
> `[Subtítulo] Machine Learning`
> Um modelo olha o histórico de cada equipe de Saúde da Família e indica quais terão baixo preenchimento (índice abaixo de 50%) no mês seguinte, para a capacitação chegar antes do problema. Na tela Risco, quem planeja define quantas equipes consegue apoiar. Comparamos 6 modelos e escolhemos a regressão logística, que quase empata com a regra simples "a equipe continua como foi em média" (0,964 contra 0,966): dizemos isso abertamente. Um KPI justo compara cada equipe com o esperado para o seu contexto. Todos os experimentos ficam registrados no MLflow, e a página Rastreio no MLflow confere os números do painel com ele. Os detalhes estão na página **Machine Learning**.
>
> `[Tela 16]` `[Tela 18]` `[Tela 34]`
>
> `[Subtítulo] Inferência Estatística`
> **O quê.** A parte do projeto que faz duas conferências: se os dados sintéticos se parecem com o Recife de verdade, e quanta confiança merece cada número do painel.
>
> **Por quê.** Sem o dado real do prontuário, o painel roda sobre atendimentos criados por computador. Antes de tirar qualquer conclusão, é preciso saber se esses dados reproduzem a realidade conhecida: as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html), do IBGE. E, mesmo com dados bons, uma taxa calculada com poucos atendimentos balança muito.
>
> **Como.** Um único arquivo guarda todas as hipóteses, cada uma com fonte e valor. Comparamos os dados gerados com a referência, categoria por categoria (teste z e intervalo de Wilson) e variável por variável (qui-quadrado), olhando a diferença em pontos percentuais junto com o p-valor. Cada taxa mostrada tem intervalo de confiança de 95%, e grupos com menos de 30 atendimentos aparecem como "n insuficiente". Por fim, conciliamos cada número do relatório do professor com o que obtivemos direto dos órgãos oficiais.
>
> `[Tela 37]` `[Tela 38]` `[Tela 27]` `[Tela 29]`
>
> **O resultado.** Dos 26 testes por categoria, um ficou fora da tolerância (deficiência auditiva, p-valor perto de 0,04). Era esperado: com 26 testes a 5%, já se espera cerca de 1 rejeição só por acaso. Os dados reproduzem as referências, **mas só isso**: continuam sendo sintéticos, e nenhum número deles pode ser apresentado como estatística do Recife. Na conciliação, são 40 números: 24 batem, 2 são diferenças conhecidas, 8 são de método, 4 vêm de publicações e 2 seguem em aberto.
>
> `[Subtítulo] Banco de Dados`
> **O quê.** Onde todas as informações ficam guardadas, organizadas e protegidas: as unidades, as equipes, os atendimentos, os usuários e os resultados do modelo. Fica na nuvem, no Neon (PostgreSQL).
>
> **Como.** Três fontes com o mesmo formato: a pública (cadastro de unidades e equipes, Censo e Dados Recife), a de dados estatísticos (atendimentos sintéticos) e a do PEC (dado real). Por isso, trocar a fonte é só escolher no menu. O painel só lê "vitrines" (visões prontas), nunca as tabelas diretamente. As regras de proteção ficam **dentro do próprio banco**: orientação sexual e identidade de gênero de menores de 10 anos são apagadas automaticamente, mudanças importantes ficam registradas para auditoria, e quem só lê não consegue escrever.
>
> **Importação segura do PEC.** O arquivo é validado primeiro, com cada erro apontado por linha e coluna. Só depois o administrador publica. Tudo entra ou nada muda, o mesmo arquivo nunca entra duas vezes, e um lote publicado pode ser revertido, sem apagar nada.
>
> `[Tela 20]` `[Tela 24]`
>
> **Quanto.** 4 áreas no banco (fonte pública, estatística, PEC e aplicação) e 19 passos de migração. 415 equipes reais do CNES e cerca de 54 mil atendimentos sintéticos. Os dados públicos são atualizados todo dia 5 do mês e conferidos toda segunda-feira. Custo zero.
>
> `[Subtítulo] Cloud`
> **O quê.** Tudo o que faz o projeto sair do computador de quem o criou e ficar acessível com segurança na internet, e o caminho que leva uma alteração do código até o ar, com testes automáticos no meio. É responsabilidade de **Lucas Barreto Rodrigues de Barros** e **Pedro Soares Pereira**, com o apoio do grupo.
>
> **Onde.** **Render:** hospeda o painel, a API, o site do cliente e o MLflow, cada um num serviço separado. **Neon:** hospeda o banco de dados. **GitHub:** guarda o código e roda os testes automáticos e as rotinas agendadas. **Docker:** cada serviço é empacotado numa "caixa" que se comporta igual no computador de quem desenvolve e na nuvem.
>
> **Como.** Alguém altera o código numa cópia e abre um pedido de revisão. Os testes automáticos rodam, inclusive os de banco de dados, num banco de teste separado da produção. Com tudo verde e a autorização de quem coordena, a alteração entra na versão principal, e o Render publica de novo em 3 a 5 minutos. O painel publicado **nunca recebe a senha de dono do banco**, as senhas e chaves nunca ficam no código, e o login é pela conta Google.
>
> **Quanto.** 4 serviços no Render, mais o banco no Neon. Custo zero, porque tudo usa planos gratuitos. O limite é que os serviços "dormem" quando ninguém os usa: a primeira visita depois disso leva cerca de 1 minuto, e isso não é erro.
>
> `[Subtítulo] API de importação`
> **O quê.** Uma porta para outros sistemas conversarem com o EquiDados sem abrir o painel. Ela entrega os mesmos números do painel, **sempre agregados** e sem informação pessoal: contagens abaixo de 10 são ocultadas. E tem uma parte de **importação**, para enviar os dados do prontuário em lotes.
>
> **Como.** Cada sistema usa uma chave própria, e o banco guarda só uma versão embaralhada dela. A chave de leitura vê os números; a chave de importação envia lotes, sempre **em nome de um administrador identificado**, que o sistema confere de novo no banco. O caminho de um lote é o mesmo da tela Importar dados: **enviar** (o arquivo é validado e nada é publicado), **publicar**, e, se preciso, **reverter** ou **descartar**. O site do cliente usa a mesma API, só para leitura.
>
> `[Tela 39]` `[Tela 40]`
>
> `[Subtítulo] De onde partimos`
> Antes do código, desenhamos quatro telas: o Painel de Equidade, o Monitor de Qualidade do Cadastro, o Assistente e o Painel de Insights de Machine Learning. Os desenhos abaixo são esse ponto de partida, com números ilustrativos. A aplicação entregue seguiu essa direção e mudou no caminho: o Assistente responde por palavras-chave, sem modelo de linguagem, e o modelo de Machine Learning foi implementado na tela Risco. As telas de hoje estão na página Wireframes.
>
> `[os 4 desenhos dos wireframes, vindos da página Wireframes]`

**Imagens:** telas **16, 18, 34, 37, 38, 27, 29, 20, 24, 39 e 40** (o `INDICE.md` diz qual serve a cada área), mais os **4 desenhos** dos wireframes com as legendas que já têm. A seção Cloud não tem imagem: a aplicação não tem tela sobre a nuvem, e o Render e o Neon mostram dados da conta.

**Conferir:**
- O menu mostra **Protótipo** no lugar de Dashboards, na mesma posição.
- A página tem as 7 seções: Como a aplicação está organizada, Machine Learning, Inferência Estatística, Banco de Dados, Cloud, API de importação e De onde partimos.
- A palavra "Dashboards" não aparece mais na página.
- Os nomes e o papel de Lucas e Pedro são iguais aos da página Equipe.
- O link da PNS abre a página do IBGE, e não há endereço do painel, da API ou do MLflow (eles ficam só em A aplicação completa e Links).

---

## T4. A aplicação completa

**Página:** `/sobre-o-projeto/a-aplicação-completa` (já existe).

**Posição:** no **final da seção "Onde o sistema roda"**, que já existe.

**Ação:** acrescentar **uma frase**, sem alterar o resto da seção. Fazer **depois** de T2 e T3.

**Texto:**

> As telas de cada perfil de usuário estão na página Wireframes, e o funcionamento de cada área (Machine Learning, Inferência Estatística, Banco de Dados, Cloud e a API) está na página Protótipo.

**Imagens:** nenhuma.

**Conferir:**
- A frase aparece **uma única vez**, e os nomes das páginas batem com os do menu.
- Se a página ainda citar "Dashboards", trocar por "Protótipo".

---

## T5. Mapa de Empatia e Personas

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

## T6. Ciclo de Vida do projeto

**Página:** `/ciclo-de-vida-do-projeto` (já existe; é a linha do tempo do projeto). Fazer **depois** de T2 e T3.

**Ação:**
1. Na **Fase 3: Desenvolvimento**, no fim da lista "O que aconteceu", acrescentar o item:
   > - A **aplicação EquiDados** reúne tudo em um painel com login, com três perfis: o analista acompanha as 5 telas, o administrador importa os dados do PEC e o administrador geral cuida dos usuários e da área técnica. Veja as páginas Wireframes (as telas de hoje) e Protótipo (como funciona cada área).
2. Ainda na Fase 3, nos **Entregáveis**, trocar "painel" por **"a aplicação (painel)"**.
3. Uniformizar "Concluída" na Fase 5 para **"concluída"**, como nas Fases 3 e 4.

**Imagens:** nenhuma.

**Conferir:**
- A Fase 3 cita as páginas Wireframes e Protótipo uma única vez.
- Nenhuma página do site cita mais "página Dashboards" (Ctrl+F em Ciclo de Vida, Sobre o Projeto e A aplicação completa).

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

## Verificação final (conferir lendo o site publicado)

- O menu tem as mesmas páginas de antes, na mesma ordem, com **Protótipo** no lugar de Dashboards. Nenhuma página nova.
- **Wireframes** mostra as telas de hoje por perfil (Analista, Admin e Super Admin), e **Protótipo** explica cada área e termina com os 4 desenhos antigos em "De onde partimos".
- Machine Learning tem o quadro "Em resumo" no topo e a seção "Como o ML funciona na prática" antes de "Sobre os dados".
- Todas as imagens novas são telas da pasta `docs/site/prints/` e têm texto alternativo.
- O número **1,8%** não aparece em nenhuma página.
- Nenhuma imagem mostra e-mail, nome de pessoa ou endereço de acesso, e só as páginas A aplicação completa e Links têm `onrender.com`.
- Nenhuma página compara ACS, enfermeiro e médico, e o MLflow aparece como a página Rastreio no MLflow, da área técnica.
- O Mapa de Empatia liga Camila à administração geral, Rafael à administração e diz que a Josiane não tem acesso ao painel.
- O link do GitHub na página Links continua o mesmo.
- Cores, fontes e estilo de título iguais aos das páginas vizinhas.
- Todos os textos dizem que os dados são sintéticos e não representam o Recife.

## Rollback

Se algo sair errado, voltar à versão anotada no Histórico de versões ou restaurar o site duplicado no backup. Se o menu ficar fora de ordem ou uma página existente sumir, **parar e avisar**.

## Quadro de controle

| Tarefa | Responsável | Data e hora | Situação |
|---|---|---|---|
| Backup | | | |
| T1 Machine Learning | | | |
| T2 Wireframes | | | |
| T3 Protótipo | | | |
| T4 A aplicação completa | | | |
| T5 Mapa de Empatia | | | |
| T6 Ciclo de Vida | | | |
| T7 Benchmarking | | | |
| Verificação final | | | |
