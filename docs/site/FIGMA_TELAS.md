# EquiDados no Figma: as telas da aplicação hoje

Guia para montar ou atualizar no Figma (arquivo "Equidados") as telas **da versão atual** do painel. Cada tela tem a referência do print correspondente em `docs/site/prints/` (número de 01 a 40, o mesmo do `INDICE.md`): **o print é a verdade**; este texto diz o que há em cada tela, com os rótulos exatos.

Regras que valem para todas as telas:
- A unidade de análise é a **equipe** de Saúde da Família. Nenhuma tela avalia pessoas nem compara ACS, enfermeiro e médico.
- Os números dos prints são de **dados sintéticos** (fonte "Dados estatísticos") e não representam o Recife. Nos frames, usar os mesmos números dos prints ou deixar claro que são ilustrativos.
- Nenhum frame deve mostrar e-mail real. Onde aparecer e-mail, usar `nome@instituicao.org`.

---

## 1. Base visual (tokens)

| Token | Valor | Uso |
|---|---|---|
| Roxo principal | `#4A1D8F` | Botão primário, link, valor dos cartões, item ativo do menu, primeira cor dos gráficos |
| Fundo da página | `#F5F6FA` | Área de conteúdo |
| Fundo de cartões e blocos | `#FFFFFF` | Cartões, blocos com borda, tabelas |
| Texto | `#1F2430` | Texto corrido e títulos |
| Texto secundário (rótulo de cartão) | `#6B6880`, 13 px | Rótulo acima do número |
| Borda | `#E6E8EF` (blocos `#E3E0EE`) | Cartões e blocos |
| Barra lateral | fundo `#EFE9FB`; destaque `#E2D8F6` | Menu |
| Raio dos cantos | 12 px (itens do menu 8 px) | Cartões, botões, blocos |
| Fonte | **Inter** 400, 600 e 700; títulos 600; título da página 1,6 rem | Tudo |
| Cores dos gráficos (ordem) | `#4A1D8F` `#F59E0B` `#16A34A` `#E5484D` `#7C5CC4` `#0EA5E9` `#8E24AA` `#546E7A` | Séries e categorias (ex.: distritos 01 a 08) |
| Faixas de preenchimento | Baixa `#C62828` (< 50%) · Moderada `#EF9100` (50% a < 80%) · Alta `#2E7D32` (≥ 80%) · Sem atendimentos / n insuficiente `#969696` | Mapas, pílulas e tabelas |
| KPI justo | Abaixo `#E53935` · Dentro `#9E9E9E` · Acima `#26A69A` | Gráfico do KPI justo |

Frame de referência: **desktop 1400 px** de largura, barra lateral de **300 px** à esquerda e conteúdo centralizado com cerca de 1090 px.

---

## 2. Componentes que se repetem

| Componente | Como é |
|---|---|
| **Barra lateral** | Logo EquiDados ("Para uma saúde mais equitativa em Recife") e o botão « para recolher. Grupos de menu com rótulo cinza: **Painel**, **Técnico** e **Administração**. Item com ícone à esquerda; item ativo com fundo branco e texto roxo. Abaixo, uma linha e **Fonte de dados** (?) com três botões: Pública, Dados estatísticos (selecionado, borda roxa) e PEC. No fim, a legenda com o usuário e o papel e o botão **Sair**; para o Super Admin, o interruptor **Modo técnico** (?). |
| **Selo de dado sintético** | Bloco amarelo claro no topo de toda tela, ícone de frasco, título **Dados SINTÉTICOS** e o texto "Dados gerados estatisticamente: imitam proporções do Recife (PNS 2019, Censo 2022), não são pessoas. Não use como estatística do Recife." Abaixo, uma linha cinza com a fonte e a data de atualização. |
| **Filtro de período** | Rótulo **Período dos atendimentos** (?), campo de data com intervalo (dd/mm/aaaa – dd/mm/aaaa) e ícone de calendário, e três botões: **Tudo**, **Últimos 90 dias**, **Últimos 30 dias**. Fica no topo das telas Visão geral, Mapas, Equidade e qualidade, Equipes e Estatística (não existe na tela Risco). |
| **Cartão de número** | Fundo branco, borda, raio 12, padding 18. Rótulo cinza de 13 px com ícone (?) e o número grande em roxo `#4A1D8F`, peso 700. |
| **Bloco de gráfico** | Bloco branco com borda; gráfico; abaixo, a legenda de leitura em três partes, com ícone (i): **O que mostra:** … **Como ler:** … **Cuidado:** … |
| **Tabela** | Tabela com cabeçalho cinza, linhas brancas, ícones de baixar e ampliar no canto ao passar o mouse. |
| **Aviso** | Azul (informação), amarelo (atenção), verde (sucesso) e vermelho (erro), com ícone e texto. |
| **Pílulas / botões segmentados** | Opções lado a lado; a escolhida com fundo lilás e borda roxa. |

---

## 3. Telas do perfil Analista (grupo Painel)

O analista vê só o grupo **Painel**. Prints **01 a 18**.

### 3.1 Menu do analista · print 01
Barra lateral com o grupo **Painel**: Visão geral, Equidade e qualidade, Mapas, Equipes, Risco de baixo preenchimento. Sem os grupos Técnico e Administração.

### 3.2 Visão geral · prints 02 a 05
- Filtro de período (02 mostra o calendário aberto; 03, os últimos 90 dias aplicados).
- Cartões: **Atendimentos**, **Raça/cor preenchida**, **Deficiência preenchida**, **Equipes · Unidades**.
- **Preenchimento por distrito sanitário**: tabela por distrito.
- **Território e linha de base do Recife** (dados reais do CNES e do Censo): cartões **Unidades de saúde**, **Equipes cadastradas**, **Equipes ESF ativas**, **Distritos sanitários**; gráficos **Unidades por distrito sanitário**, **Equipes por tipo**, **População por raça/cor (Censo 2022)** e **Pessoas com deficiência (2 anos ou mais)**.
- Expansores no fim: achado de qualidade (unidades sem Distrito Sanitário no CNES) e **Atualização dos dados públicos**.

### 3.3 Mapas · prints 06 e 07
- Botões segmentados **Ver**: Por distrito sanitário | Unidades de saúde.
- **Por distrito** (06): segmentado **Indicador**, mapa do Recife com os Distritos 1 a 8 coloridos e o nome de cada distrito, tabela ao lado.
- **Unidades de saúde** (07): pílulas **Faixa de raça/cor** (Baixa, Moderada, Alta), cartões **Unidades no mapa**, **Equipes ESF**, **Faixa baixa**, **Atendimentos**; mapa com um ponto por unidade, na cor da faixa, e nomes de bairro; tabela.

### 3.4 Equidade e qualidade · prints 08 a 11
- **Taxa de pergunta** (08): quatro cartões (**Raça/cor**, **Deficiência**, **Orientação sexual (10+)**, **Identidade de gênero (10+)**) e dois cartões de recusa (**Recusaram informar orientação (entre perguntados)** e **… identidade de gênero …**). Linha de rodapé com o total de atendimentos e de pessoas com 10 anos ou mais.
- **Por distrito sanitário** (09): segmentado **Indicador**, mapa e tabela com intervalo de confiança.
- **Raça/cor registrada em cada distrito** (10): colunas lado a lado, registrado × Censo 2022.
- **Evolução mensal** (11): uma linha por campo (Deficiência, Gênero (10+), Orientação (10+), Raça/cor), eixo de 0 a 100%, meses no eixo X. Expansor **Distribuição das categorias informadas**.
- **Exportar**: botão para baixar o Excel.
- **Não incluir** gráfico ou filtro por tipo de profissional.

### 3.5 Equipes · prints 12 a 14
- Filtros: **Distrito**, **Unidade**, **Equipe** (com "Todos"), botão **Limpar filtros**; pílulas **Faixa de raça/cor** (Baixa e Moderada marcadas); campo numérico **Mínimo de atendimentos** (30, com − e +).
- Cartões: **Equipes na faixa baixa**, **Equipes na faixa moderada**, **Equipes na faixa alta** e, abaixo, largo, **Equipes mostradas no ranking**.
- **Ranking** (13): tabela das equipes com menor preenchimento.
- Ao escolher uma equipe: gráfico **Evolução: <equipe>**.
- 14 mostra a mesma tela com os últimos 90 dias aplicados.

### 3.6 Risco de baixo preenchimento · prints 15 a 18
- Sem filtro de período (o modelo usa o histórico completo).
- Aviso amarelo de modelo treinado em dados sintéticos.
- Cartões (15): **Mês previsto**, **Equipes em risco alto**, **AUC no teste**, **Equipes baixas captadas no top 20%**, **AUC no controle negativo**; aviso azul de que o modelo **praticamente empata** com a média histórica da equipe.
- **Quais equipes priorizar** (16): controles deslizantes **Capacidade de apoio por mês (% das equipes)** (5 a 50) e **Probabilidade mínima de baixo preenchimento**; filtros de distrito, unidade e equipe; interruptor **Somente risco alto**; cartões **Equipes no filtro**, **Em risco alto (capacidade)**, **Probabilidade média**; gráfico das 15 equipes de maior risco; histograma das probabilidades; tabela; botão **Baixar lista (CSV)**.
- **Quão bem o modelo funciona** (17): tabela comparando o modelo com as regras simples e gráfico de importância das variáveis.
- **KPI justo: preenchimento comparado com o esperado** (18): filtros **Distrito** e **Situação**; cartões **Equipes no filtro**, **Abaixo do esperado**, **Acima do esperado**, **Correlação de postos bruto × ajustado**; gráfico de pontos (cada ponto é uma equipe, nas cores do KPI justo); tabela; expansor **Como o KPI é calculado e o que o contexto explica**.
- Expansor **Como funciona e quais os limites**. No fim, uma legenda diz que a conferência com o MLflow fica na página Rastreio no MLflow, da área técnica.

---

## 4. Telas do perfil Admin

O admin vê tudo do analista e, no grupo **Administração**, **Importar dados**. Prints **19 a 21**.

### 4.1 Menu do admin · print 19
Grupo **Painel** (5 telas) e grupo **Administração** com **Importar dados**.

### 4.2 Importar dados · prints 20 e 21
- Aviso azul **Importação do PEC**: a página grava somente na fonte PEC; o arquivo deve ser desidentificado (sem nome, CPF, CNS, telefone ou endereço).
- Expansor **Como preencher a planilha (exemplo e guia das colunas)** (21): botões **Baixar exemplo (CSV)** e **Baixar exemplo (Excel, com instruções)**, tabela **Exemplo de preenchimento** (6 linhas fictícias), tabela **O que significa cada coluna** e lista de regras.
- Envio (20): **Arquivo CSV (UTF-8)** (arrastar ou escolher) e botão **Enviar e validar**.
- Estados depois do envio (desenhar como variantes, sem print): **Lote N** com erro vermelho "N problema(s) bloqueiam a publicação" e a tabela de erros por linha e coluna; ou verde "N linhas válidas. Nada foi publicado ainda.", avisos em amarelo, botões **Publicar lote** e **Descartar**; depois, "Lote publicado e ativo: já aparece na fonte PEC."
- **Lotes**: tabela do histórico, seletor **Lote ativo** e botão **Reverter lote**. No frame, usar e-mails fictícios.

---

## 5. Telas do perfil Super Admin

O administrador geral vê tudo. Com o **Modo técnico** ligado, aparece o grupo **Técnico**. Prints **22 a 38**.

### 5.1 Menu do Super Admin · print 22
Grupos **Painel** (5), **Técnico** (Metodologia, Estatística, Assistente, Rastreio no MLflow, Consultas, Consultas avançadas, Validação, Conciliação) e **Administração** (Importar dados, Gestão de dados, Usuários). Interruptor **Modo técnico** ligado no fim da barra.

### 5.2 Usuários · print 23
Bloco **Cadastrar ou alterar**: campo **E-mail da conta Google** (placeholder `nome@instituicao.org`), opções **Papel** (Analista (só consulta o painel) · Admin (gerente: consulta e importa dados) · Super Admin (tudo: parte técnica, gestão de dados e usuários)), interruptor **Ativo** e botão **Salvar**. Abaixo, a tabela **Usuários** (E-mail, Papel, Ativo, Cadastrado em), com e-mails fictícios no frame.

### 5.3 Gestão de dados · print 24
Abas **Cadastros (CRUD)**, **Procedimentos**, **Funções**, **Triggers e auditoria**. Em Cadastros, segmentado **Tabela** (Unidades, Equipes, Pessoas, Atendimentos) e **Ação** (criar, editar, excluir), busca, tabela e formulário com **Salvar**. Aviso azul: altera só os dados estatísticos.

### 5.4 Metodologia · print 25
Seções **Fontes de dados** (Dados públicos, Dados estatísticos, PEC/e-SUS), **Definições**, **Como os dados estatísticos são gerados** (expansor de hipóteses), **Privacidade** e **Rastreabilidade**.

### 5.5 Estatística · prints 26 a 31
- Filtro de período, **Indicador**, **Mínimo de atendimentos por equipe**; cartões **Equipes**, **Atendimentos**, **Média**, **Mediana**, **Moda (classe modal)**, **Desvio padrão** (26).
- Blocos numerados: 1 e 2 distribuição e boxplot por distrito, com expansor das equipes atípicas (27); 3 e 4 média e desvio por distrito e equipes por faixa (28); 5 **Correlação entre duas variáveis**, com **Eixo X** e **Eixo Y**, e 6 **Matriz de correlação**, com o segmentado **Coeficiente** Pearson | Spearman (29); 7 tendência mensal (30); **Medidas por indicador** (31).
- No frame da correlação, usar **Deficiência × Raça/cor**, como no print.

### 5.6 Assistente · prints 32 e 33
Aviso azul **Como funciona** (palavras-chave, sem IA generativa); campo **Sua pergunta** com botão **Perguntar**; pílulas **Ou escolha uma pergunta pronta** (10 perguntas). Resposta (33): título com a pergunta, uma frase, gráfico de barras, tabela e botão para baixar o Excel.

### 5.7 Rastreio no MLflow · print 34
Aviso verde "Run mock · prevê 2026-09 encontrado no MLflow: todas as métricas conferem."; tabela **Métrica | Nesta tela | No MLflow | Confere** com 7 linhas; botões **Run desta execução**, **Experimentos**, **Modelos registrados**; variante com aviso de servidor acordando e botão **Tentar de novo**.

### 5.8 Consultas · print 35
Filtro **Distrito** e **Limpar filtros**; cartões **Distritos**, **Atendimentos**, **Últimos 90 dias**, **Completude de raça/cor (média)**; gráficos **Atendimentos por distrito** e **Pretos e pardos: observado × referência**; **Tabela**.

### 5.9 Consultas avançadas · print 36
Abas **1 · Equipes sem atendimento**, **2 · Cadastro × atendimentos**, **3 · Acima da média**, **4 · Acima da proporção**. Cada aba: texto explicando a consulta, controles (ex.: deslizante **Janela (últimos N dias até hoje)**, **Distrito**, **Tipo de equipe**), cartões, gráfico, tabela e expansor **Ver o SQL desta consulta**.

### 5.10 Validação · print 37
Segmentado **Nível de confiança**; cartões **Testes por categoria**, **Fora da tolerância**, **Rejeições de H₀**, **Registros analisados**; seções **Por categoria** (tabela e gráfico, botão **Baixar resultados (CSV)**), **Por variável: qui-quadrado de aderência**, **Pretos e pardos por distrito**.

### 5.11 Conciliação · print 38
Cartões **Bate**, **Diferença conhecida**, **Em aberto**, **Método diferente**, **Referência externa**; seção **Linha a linha** com pílulas **Bloco** e **Situação**, tabela e botão **Baixar conciliação (CSV)**; seção **População por Distrito Sanitário**. Não incluir o quadro de perguntas para o professor.

---

## 6. API (fora do painel) · prints 39 e 40

Não é tela do painel: é a documentação automática da API (página `/docs`), útil só como referência. Rotas de **dados** (saúde, fontes, território, resumo, distritos, equipes, risco, atualizações) e de **importação** (listar, enviar, publicar, reverter e descartar lotes), todas com cadeado (exigem chave). Se for representada no Figma, usar um frame simples com a lista de rotas.

---

## 7. Lista de frames sugerida

| Página do Figma | Frames |
|---|---|
| 00 Base | Tokens (cores, fonte, faixas), componentes da seção 2 |
| 01 Analista | Menu; Visão geral; Mapas (distrito, unidades); Equidade e qualidade; Equipes; Risco |
| 02 Admin | Menu; Importar dados (envio, guia, erro, válido, publicado, lotes) |
| 03 Super Admin | Menu com Modo técnico; Usuários; Gestão de dados; Metodologia; Estatística; Assistente (início, resposta); Rastreio no MLflow; Consultas; Consultas avançadas; Validação; Conciliação |
| 04 Protótipo (histórico) | Os 4 wireframes originais, sem alteração |
