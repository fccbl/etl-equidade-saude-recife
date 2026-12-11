# EquiDados: manual do usuário

Equidade em saúde no Recife. Como usar o painel e os demais sites do projeto.

## 1. Para que serve

O EquiDados mostra **onde o cadastro de saúde está incompleto** nos campos de raça/cor, deficiência, orientação sexual e identidade de gênero, e quais equipes de Saúde da Família precisam de apoio. A ideia é priorizar capacitação de **equipes**, nunca avaliar pessoas.

Importante: hoje o sistema usa **dados estatísticos** (sintéticos), calibrados com dados públicos (CNES, Censo 2022). Eles não são estatística do Recife. Quando o Sistema PEC enviar um lote real, os mesmos painéis passam a mostrar o dado real.

## 2. Os sites e para que cada um serve

| Site | Endereço | Para quem | O que faz |
|---|---|---|---|
| **Painel EquiDados** | https://equidados-app.onrender.com | Equipe da Secretaria (com login) | Painel completo: 5 telas, mapas, previsão de risco e importação do PEC |
| **Site do cliente** | https://equidados-web.onrender.com | Qualquer pessoa, sem login | Versão simples, só de leitura, com os números principais |
| **API** | https://equidados-api.onrender.com/docs | Quem integra sistemas (equipe técnica) | Entrega os dados em formato de máquina |
| **MLflow** | https://equidados-mlflow.onrender.com | Equipe técnica e professores | Registro dos experimentos de Machine Learning |
| **Site do projeto** | https://sites.google.com/cesar.school/equidados/sobre-o-projeto | Qualquer pessoa | Apresenta o projeto e a equipe |

**Dica:** os serviços usam um plano gratuito e "dormem" quando ficam parados. Na primeira visita, a página pode levar **cerca de 1 minuto** para abrir. Espere e não clique de novo.

## 3. Quem pode fazer o quê

| | Analista | Administrador | Super administrador |
|---|---|---|---|
| Ver as 5 telas do painel | sim | sim | sim |
| Importar dados do PEC | não | sim | sim |
| Gerenciar usuários | não | não | sim |
| Modo técnico (estatística, assistente, consultas; ver 4.9) | não | não | sim |

O super administrador é a equipe responsável pelo sistema. Quem define quem entra e com qual perfil é ele.

## 4. Painel EquiDados

### 4.1 Como entrar
1. Abra https://equidados-app.onrender.com.
2. Clique em **Entrar** e escolha a sua conta Google institucional.
3. Se a sua conta estiver cadastrada, o painel abre. Se aparecer "A conta ... não está autorizada", peça a um administrador do projeto para cadastrar o seu e-mail.

Para sair, use o botão **Sair** na barra lateral, abaixo do seu e-mail.

**Acesso de demonstração.** Quem recebeu um usuário e uma senha de demonstração (por exemplo, quando a conta institucional não consegue usar o login Google) abre **Acesso de demonstração (usuário e senha)**, abaixo do botão Entrar, e clica em **Entrar na demonstração**. A conta vale por tempo limitado e só fica aberta em um lugar por vez: entrar em outro navegador encerra a sessão anterior. Recarregar a página inteira (F5) pede o login de novo. Depois de 5 senhas erradas seguidas, espere 1 minuto. A conta de demonstração pode usar tudo, inclusive a importação, mas não cria nem altera contas de usuário: a tela **Usuários** mostra só um aviso.

![Tela de entrada](img/app_login.png)

### 4.2 A barra lateral
- **Menu:** as telas do painel, listadas abaixo.
- **Fonte de dados:** escolhe de onde vêm os números: **Pública** (CNES, IBGE: território e população, sem atendimentos), **Dados estatísticos** (dados sintéticos de atendimentos) ou **PEC** (dado real, quando houver). Ao trocar a fonte, o menu e os filtros mostram só o que a fonte consegue gerar: na fonte Pública (ou no PEC antes do primeiro lote), ficam apenas **Visão geral** e **Mapas**; **Equidade e qualidade** e **Equipes** aparecem quando há atendimentos; **Risco** só aparece quando existe um modelo treinado para a fonte (hoje, só nos Dados estatísticos). Os filtros (distrito, unidade, equipe) listam apenas o que tem dado. Quando o dado é sintético, um aviso **"Dados SINTÉTICOS"** aparece no topo de todas as telas.
- **Modo técnico:** aparece só para o super administrador. Ao ligar, o menu ganha o grupo **Técnico** (ver 4.9).
- Seu e-mail e perfil, e o botão **Sair**.

### 4.2.1 Filtro de período
As telas que mostram atendimentos têm, no topo, o filtro **Período dos atendimentos**: **Visão geral**, **Mapas**, **Equidade e qualidade**, **Equipes** e **Estatística** (modo técnico). Escolha a data inicial e a final (inclusive) no calendário ou digitando, ou use os atalhos **Tudo**, **Últimos 90 dias** e **Últimos 30 dias** (contados a partir da data mais recente da fonte). Cada tela tem o seu próprio período, e os limites vêm dos dados da fonte escolhida. O filtro não aparece na fonte Pública, que não tem atendimentos, nem na tela **Risco**, porque o modelo usa o histórico completo e prevê o mês seguinte ao último dado. Dois cuidados: em períodos curtos cada equipe tem poucos atendimentos e muitas taxas aparecem como "n insuficiente"; na tela **Equipes**, diminua o "Mínimo de atendimentos" se o ranking ficar vazio. Se a data inicial ou final cair no meio de um mês, o gráfico mensal mostra esse mês só com os dias escolhidos.

![Filtro de período com o calendário em português](img/painel_filtro_periodo.png)

### 4.3 Como ler as telas
Cada tela traz um texto curto de **"O que mostra"** e **"Como ler"**. Duas regras valem para todas:
- Compare locais pela **taxa** (percentual), não pela contagem.
- Taxas calculadas com **poucos atendimentos** (menos de 30) aparecem marcadas como instáveis ou em cinza. Não tire conclusões delas.

As **faixas de preenchimento** são as mesmas em todo o painel: **Baixa** (abaixo de 50%), **Moderada** (de 50% a menos de 80%) e **Alta** (80% ou mais).

### 4.4 Visão geral
Mostra o resumo do preenchimento por **distrito sanitário**, com barras (barra mais cheia = maior preenchimento) e a base do território: unidades de saúde, equipes, população por raça/cor (Censo 2022) e pessoas com deficiência. Comece por aqui. Os números de atendimentos e o preenchimento por distrito respeitam o **período** escolhido no topo da tela; a parte do território (unidades, equipes e Censo) não depende dele.

![Visão geral](img/painel_visao_geral.png)

### 4.5 Equidade e qualidade
Mostra a **taxa de pergunta** de cada campo (raça/cor, deficiência, orientação e gênero): quantos atendimentos tiveram o campo perguntado. Dá para ver por distrito e mês a mês. A tela não compara tipos de profissional (ACS, enfermeiro, médico): nos dados estatísticos essa diferença é uma premissa da simulação, sem base real, e volta a ser analisada quando o dado do PEC chegar. Use o seletor **Indicador** para trocar o campo. O filtro **Período dos atendimentos**, no topo, vale para todos os gráficos e tabelas da tela. No fim da tela, **Baixar Excel** salva todas as tabelas.

- **Raça/cor por distrito:** cada distrito tem uma coluna para cada raça/cor, lado a lado, com a mesma escala de 0 a 100%. O primeiro grupo, **Censo 2022** (mais claro), mostra a população do Recife para comparar.
- **Evolução mensal:** as 4 linhas (raça/cor, deficiência, orientação, gênero), mês a mês, somando todos os atendimentos. Os meses mostrados são os do período; se a data inicial ou final cair no meio de um mês, esse mês aparece só com os dias escolhidos.

![Equidade e qualidade](img/painel_equidade.png)

![Raça/cor por distrito, ao lado do Censo 2022](img/painel_equidade_raca_cor_censo.png)

### 4.6 Mapas
Duas visões, no seletor **Ver**:
- **Por distrito sanitário:** o Recife colorido pelo indicador que você escolher.
- **Unidades de saúde:** cada unidade como um ponto, colorido pela faixa de preenchimento. Use os botões de faixa para mostrar só algumas.

Passe o mouse sobre o mapa para ver os valores. O filtro **Período dos atendimentos** fica logo abaixo do seletor **Ver** e vale para as duas visões: o preenchimento por distrito e por unidade passa a considerar só os atendimentos do período.

Os nomes aparecem no próprio mapa. No mapa por distrito, cada distrito mostra o seu nome (Distrito 1 a Distrito 8) e, ao passar o mouse, a lista dos seus bairros. No mapa de unidades, aparece o **nome do bairro** de cada grupo de unidades; só entram os nomes que cabem sem se sobrepor, então **filtre por distrito** para ver mais bairros. O nome do bairro também está no balão de cada unidade e na tabela abaixo do mapa.

![Mapa por distrito sanitário](img/painel_mapas_distritos.png)

![Mapa das unidades de saúde](img/painel_mapas_unidades.png)

### 4.7 Equipes
Lista as equipes de Saúde da Família com **menor preenchimento**, para decidir onde apoiar primeiro. Use os filtros em cascata no topo (Distrito, depois Unidade, depois Equipe: cada escolha reduz as opções seguintes) e **Limpar filtros** para voltar. Escolha uma equipe para ver a sua evolução mês a mês.

Como ler os números do topo:
- **Mínimo de atendimentos** é um filtro, não um total: equipes com menos atendimentos que isso no período ficam fora.
- **Equipes na faixa baixa, moderada e alta** contam **equipes** (não atendimentos) de cada faixa de raça/cor, entre as que passaram no mínimo. Não dependem do botão de faixa.
- **Equipes mostradas no ranking** são as equipes das faixas marcadas no botão **Faixa de raça/cor**: é o número de linhas da tabela.

O filtro **Período dos atendimentos** fica no topo: o ranking e a evolução passam a considerar só esse período. Em períodos curtos cada equipe tem poucos atendimentos; se o ranking ficar vazio, a tela avisa. Nesse caso, diminua o **Mínimo de atendimentos** ou amplie o período.

![Equipes](img/painel_equipes.png)

### 4.8 Risco de baixo preenchimento
Aponta, para o **mês seguinte**, as equipes com maior chance de preencher pouco. Serve para **priorizar apoio**, não para avaliar profissionais.
- **Quais equipes priorizar:** use **Capacidade de apoio por mês** (de 5% a 50% das equipes) para dizer quantas equipes a gestão consegue apoiar, **Probabilidade mínima** e os filtros de distrito, unidade e equipe para refinar. Os indicadores, o gráfico das 15 equipes de maior risco e a distribuição das probabilidades acompanham o filtro. Na lista, a barra é a probabilidade estimada (quanto mais cheia, maior o risco). O botão **Somente risco alto** filtra a lista, e **Baixar lista (CSV)** salva o resultado.
- **KPI justo:** compara o preenchimento de cada equipe com o que seria esperado para o contexto dela (proporção de ACS, de idosos e de crianças, volume e mês). Cada ponto do gráfico é uma equipe: abaixo de zero preenche menos do que o esperado, acima de zero preenche mais. A equipe aparece como *precisa de atenção* quando o intervalo de 95% fica inteiro abaixo de zero; as demais ficam *dentro do esperado*. Dá para filtrar por distrito e por situação. É uma comparação entre equipes, não avalia pessoas.
- **Quão bem o modelo funciona:** mostra as métricas e os limites. Hoje o modelo praticamente empata com a média histórica da equipe, e a própria tela avisa isso. É uma demonstração.

A tela só **lê** o último resultado gravado. Nada é treinado ao abrir a página. Esta é a única tela de atendimentos **sem filtro de período**: o modelo usa o histórico completo e prevê o mês seguinte ao último dado.

![Risco de baixo preenchimento](img/painel_risco.png)

### 4.9 Modo técnico (super administrador)
Ao ligar o **Modo técnico** na barra lateral, o menu ganha o grupo **Técnico**, voltado a quem estuda os dados e a metodologia. Dessas telas, só a **Estatística** tem o filtro de período.
- **Metodologia:** definições, fontes, regras de qualidade e limites dos dados.
- **Estatística:** média, mediana, moda, variância e desvio padrão da taxa de preenchimento das equipes, com sete análises: distribuição das equipes, dispersão por distrito (boxplot, com a lista das equipes atípicas), média e desvio por distrito, equipes por faixa de preenchimento (**clique em uma fatia da rosca** para ver as equipes daquela faixa; **Voltar ao gráfico** retorna), correlação entre dois indicadores (os dois eixos nunca podem ser o mesmo indicador), matriz de correlação (Pearson ou Spearman) e tendência mensal. Cada ponto é uma **equipe**. Use o **Indicador**, o **Período**, o **Mínimo de atendimentos por equipe** e o **Distrito** para filtrar, e **Baixar Excel** para salvar as medidas.
- **Rastreio no MLflow:** confere os números da tela Risco com o registro do treino no MLflow, com botões para os experimentos e os modelos registrados. Se o servidor do MLflow estiver dormindo, a página espera até 75 segundos. Se falhar, clique em **Tentar de novo**.
- **Assistente:** responde perguntas em texto ou prontas sobre os dados agregados, com gráfico, tabela e Excel. Ele reconhece **palavras-chave** e roda consultas prontas e de leitura: **não usa inteligência artificial generativa**, não envia nada para fora e nunca mostra dado individual.
- **Consultas** e **Consultas avançadas:** a visão por distrito da Etapa 04, com filtro e comparação com a referência, e as quatro consultas avançadas (anti join, full outer join e subconsultas), com parâmetros e o SQL à vista.
- **Validação** e **Conciliação:** conferem se os dados reproduzem as proporções de referência e colocam cada número do relatório ao lado do obtido dos órgãos. Dependem da versão instalada e podem não aparecer.

Consultas, Assistente, Metodologia e as de validação usam o histórico completo, sem o filtro de período.

![Estatística](img/tecnico_estatistica.png)

![Assistente](img/tecnico_assistente.png)

## 5. Importar dados do PEC (administrador)

Disponível para administrador e super administrador, no menu **Administração > Importar dados**.

### Antes de enviar
O arquivo é um **CSV em UTF-8**, uma linha por atendimento, **sem nenhum dado que identifique a pessoa** (nome, CPF, CNS, telefone, endereço). Use os botões **Baixar exemplo (CSV)** ou **Baixar exemplo (Excel, com instruções)** na própria tela para ver o formato. Campo vazio significa "não perguntado", o que é diferente de "Não". A lista completa de colunas está em `banco_de_dados/FORMATO_IMPORTACAO_PEC.md`.

### Passo a passo
1. Na tela **Importar dados**, clique em **Arquivo CSV (UTF-8)** e escolha o arquivo.
2. Clique em **Enviar e validar**. O sistema confere formato, campos e regras.
3. Leia o resultado. Cada erro aponta a **linha** e a **coluna**. Erros **bloqueiam** a publicação. Avisos não bloqueiam.
4. Corrija o arquivo e envie de novo, se houver erro.
5. Estando tudo certo, aparece "linhas válidas. Nada foi publicado ainda". Clique em **Publicar lote** (ou em **Descartar**, se desistir). Ou tudo entra, ou nada muda. O painel passa a refletir o dado na fonte **PEC**.

### Se publicou por engano
Em **Lotes**, escolha o lote ativo e clique em **Reverter lote**. Nada é apagado: o lote só é desativado e fica registrado. Depois dá para reenviar o arquivo corrigido. O mesmo arquivo nunca entra duas vezes.

## 6. Gerenciar usuários (super administrador)

No menu **Administração > Usuários**:
1. Digite o **e-mail da conta Google** da pessoa.
2. Escolha o **Papel**: analista, administrador ou super administrador.
3. Deixe **Ativo** ligado e salve.

Para tirar o acesso de alguém, desligue **Ativo**: o histórico é mantido. O sistema não deixa remover o último super administrador ativo. Toda mudança de papel fica registrada (quem mudou, de quê para quê e quando).

## 7. Site do cliente (sem login)

Endereço: https://equidados-web.onrender.com

É a versão leve do painel, só para **leitura**. O menu lateral tem quatro seções:
- **Visão geral:** total de atendimentos, percentual de raça/cor e de deficiência preenchidos, equipes e unidades.
- **Distritos:** preenchimento de cada distrito, com barras.
- **Equipes:** equipes de Saúde da Família, com filtro por distrito.
- **Risco de baixo preenchimento:** previsão do mês seguinte. A seção e o item do menu só aparecem quando há modelo treinado para os dados.

O item da seção que está na tela fica marcado no menu, com uma barra roxa à direita (no celular, embaixo). As barras de preenchimento seguem as faixas do painel: vermelha abaixo de 50%, amarela de 50% a menos de 80% e verde a partir de 80%. No Risco, a barra roxa mostra a probabilidade estimada, sem cor de faixa. Nomes longos de equipe e unidade ocupam duas linhas, para a tabela caber na tela sem rolagem lateral.

O selo no topo avisa quando os dados são sintéticos. Contagens pequenas ficam ocultas, para proteger as pessoas atendidas (LGPD). Na primeira visita, espere o aviso "Carregando…" sumir.

![Site do cliente](img/site_web.png)

## 8. API (para quem integra sistemas)

Endereço da documentação: https://equidados-api.onrender.com/docs

A página `/docs` lista todos os endpoints e permite testá-los. A raiz do endereço (sem `/docs`) mostra "Not Found", e isso é normal.
- **Teste de saúde:** `/v1/saude` é aberto e responde `{"status":"ok"}`.
- **Dados:** os demais endereços (`/v1/resumo`, `/v1/distritos`, `/v1/equipes`, `/v1/risco`, entre outros) exigem uma **chave** no cabeçalho `X-API-Key`.
- **Escopos da chave:** **leitura** (só consulta) ou **importar** (permite criar e publicar lotes, sempre em nome de um administrador identificado).
- **Como obter uma chave:** peça à equipe técnica. As chaves são criadas por linha de comando e não ficam visíveis no site.

![Documentação da API](img/api_docs.png)

## 9. MLflow (equipe técnica)

Endereço: https://equidados-mlflow.onrender.com. Não pede login.

O MLflow guarda os **experimentos de Machine Learning**: parâmetros, métricas, gráficos e os modelos. Serve para mostrar que o trabalho é reproduzível.
- **Experiments:** 5 experimentos (validação cruzada, busca de hiperparâmetros, avaliação no teste, KPI justo e o risco de baixo preenchimento).
- **Compare:** marque dois ou mais runs e clique em **Compare** para comparar modelos.
- **Models:** os modelos registrados.

Na página técnica **Rastreio no MLflow**, os botões **Experimentos** e **Modelos registrados** abrem esta página. Ela tem tema escuro e é só de consulta: nada que você fizer aqui altera o painel. Se aparecer *Request error*, o servidor gratuito ainda está acordando: espere cerca de um minuto e recarregue.

O servidor refaz os experimentos a cada nova versão do sistema. O roteiro completo de conferência está em `ml/docs/COMO_USAR_MLFLOW.md`.

![MLflow](img/mlflow.png)

## 10. Problemas comuns

| O que aconteceu | O que fazer |
|---|---|
| A página demora ou fica em "Carregando…" | O servidor gratuito estava dormindo. Espere até 1 minuto. |
| "A conta ... não está autorizada" depois do login | O seu e-mail não está cadastrado. Peça a um administrador do projeto. |
| O botão Importar dados não aparece | O seu perfil é analista. Só administrador e super administrador importam. |
| O arquivo do PEC foi recusado | Leia a mensagem: ela indica linha e coluna. Corrija e envie de novo. |
| A página Rastreio no MLflow avisa que o MLflow não respondeu | Clique em **Tentar de novo**. O servidor pode estar acordando. |
| O MLflow mostra *Request error* | Espere cerca de um minuto e recarregue a página. |
| Aparece "Dados SINTÉTICOS" | É esperado hoje: os dados são estatísticos (sintéticos) e não representam o Recife. |
| Taxas em cinza ou marcadas como instáveis | Há poucos atendimentos (menos de 30). Não use essas taxas para decidir. |
| Aparece "Não há atendimentos no período escolhido" | O período não tem atendimentos. Amplie as datas ou clique em **Tudo** no filtro, no topo da tela. |
| O ranking de **Equipes** ficou vazio depois de escolher um período | Em períodos curtos cada equipe tem poucos atendimentos. Diminua o **Mínimo de atendimentos** ou amplie o período. |
| O filtro de período não aparece | Ele só existe nas telas de atendimentos e não existe na fonte Pública, que não tem atendimentos, nem na tela Risco. |
| A API devolve "Not Found" na raiz | Use `/docs` ou `/v1/saude`. |

Para outros problemas, fale com a equipe do projeto pela página **Equipe** do site: https://sites.google.com/cesar.school/equidados/equipe
