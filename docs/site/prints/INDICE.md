# Telas da aplicação para o Google Site

Prints da **versão atual** do EquiDados, numerados na ordem em que entram no site. Todos usam **dados sintéticos** (fonte "Dados estatísticos"): os números não representam o Recife. Nenhuma imagem mostra e-mail, nome de pessoa ou endereço de acesso.

Como usar: no Google Sites, Inserir › Imagens › Enviar, e depois clicar na imagem › ⋮ › **Texto alternativo**, colando o texto da tabela.

## Página Wireframes: telas por perfil · Analista (usuário do painel)

| Nº | Arquivo | Texto alternativo |
|---|---|---|
| 01 | `01_analista_menu.png` | Menu do analista: só o grupo Painel, com as 5 telas (Visão geral, Equidade e qualidade, Mapas, Equipes e Risco de baixo preenchimento), e o seletor de fonte de dados. |
| 02 | `02_analista_filtro_de_periodo.png` | Filtro de período no topo da tela, com o calendário em português e os atalhos Tudo, Últimos 90 dias e Últimos 30 dias. |
| 03 | `03_analista_filtro_aplicado.png` | Visão geral com os últimos 90 dias escolhidos: os números mudam conforme o período. |
| 04 | `04_analista_visao_geral_indicadores.png` | Visão geral: total de atendimentos e de equipes e o preenchimento de cada distrito sanitário. |
| 05 | `05_analista_visao_geral_territorio.png` | Visão geral: unidades por distrito sanitário e equipes por tipo, com dados reais do CNES. |
| 06 | `06_analista_mapa_distritos.png` | Mapas: preenchimento por Distrito 1 a 8, com a tabela ao lado. |
| 07 | `07_analista_mapa_unidades.png` | Mapas: unidades de saúde coloridas pela faixa de preenchimento. |
| 08 | `08_analista_equidade_taxa_de_pergunta.png` | Equidade e qualidade: taxa de pergunta de raça/cor, deficiência, orientação sexual e identidade de gênero, e a recusa em informar entre os perguntados. |
| 09 | `09_analista_equidade_por_distrito.png` | Equidade e qualidade: taxa de pergunta por distrito sanitário, no mapa e na tabela, com intervalo de confiança. |
| 10 | `10_analista_equidade_raca_cor_censo.png` | Equidade e qualidade: raça/cor registrada em cada distrito, ao lado da proporção do Censo 2022. |
| 11 | `11_analista_equidade_evolucao_mensal.png` | Equidade e qualidade: evolução mensal da taxa de pergunta dos quatro campos. |
| 12 | `12_analista_equipes_faixas.png` | Equipes: filtros de período, distrito, unidade, equipe, faixa e mínimo de atendimentos, e a quantidade de equipes em cada faixa. |
| 13 | `13_analista_equipes_ranking.png` | Equipes: ranking das equipes com menor preenchimento, para priorizar apoio. |
| 14 | `14_analista_equipes_com_periodo.png` | Equipes com o período dos últimos 90 dias aplicado: as quantidades mudam com o período. |
| 15 | `15_analista_risco_indicadores.png` | Risco de baixo preenchimento: aviso de dado sintético e indicadores do modelo (mês previsto, equipes em risco alto, nota no teste e controle negativo). |
| 16 | `16_analista_risco_equipes_a_priorizar.png` | Risco: controle de capacidade de apoio, probabilidade mínima, filtros, as 15 equipes de maior risco, a distribuição das probabilidades e a lista. |
| 17 | `17_analista_risco_qualidade_do_modelo.png` | Risco: qualidade do modelo comparada com as regras simples e o que mais pesa na previsão. |
| 18 | `18_analista_risco_kpi_justo.png` | Risco: KPI justo, com as equipes abaixo, dentro e acima do esperado para o seu contexto. |

## Página Wireframes: telas por perfil · Admin (administrador)

| Nº | Arquivo | Texto alternativo |
|---|---|---|
| 19 | `19_admin_menu.png` | Menu do administrador: as 5 telas do Painel e, em Administração, Importar dados. |
| 20 | `20_admin_importar_envio.png` | Importar dados: aviso de que o arquivo deve ser desidentificado e envio do arquivo CSV, que passa por validação antes de publicar. |
| 21 | `21_admin_importar_exemplo_e_guia.png` | Importar dados: exemplo para baixar (CSV ou Excel), linhas fictícias de exemplo e o guia de cada coluna do arquivo. |

## Página Wireframes: telas por perfil · Super Admin (administrador geral)

| Nº | Arquivo | Texto alternativo |
|---|---|---|
| 22 | `22_super_admin_menu.png` | Menu do administrador geral com o Modo técnico ligado: Painel, Técnico (Metodologia, Estatística, Assistente, Rastreio no MLflow, Consultas, Consultas avançadas, Validação e Conciliação) e Administração (Importar dados, Gestão de dados e Usuários). |
| 23 | `23_super_admin_usuarios.png` | Usuários: cadastro de um e-mail com o papel Analista, Admin ou Super Admin, e a opção de desativar. |
| 24 | `24_super_admin_gestao_de_dados.png` | Gestão de dados: criar, editar e excluir registros dos dados estatísticos (unidades, equipes, pessoas e atendimentos). |
| 25 | `25_super_admin_metodologia.png` | Metodologia: fontes de dados, definições, como os dados estatísticos são gerados e privacidade. |
| 26 | `26_super_admin_estatistica_medidas.png` | Estatística: filtros e medidas de resumo (média, mediana, moda e desvio padrão). |
| 27 | `27_super_admin_estatistica_distribuicao.png` | Estatística: distribuição das equipes e boxplot por distrito, com as equipes atípicas. |
| 28 | `28_super_admin_estatistica_media_desvio.png` | Estatística: média e desvio por distrito e equipes por faixa. |
| 29 | `29_super_admin_estatistica_correlacao.png` | Estatística: correlação entre o preenchimento de deficiência e o de raça/cor nas equipes, e a matriz de correlação. |
| 30 | `30_super_admin_estatistica_tendencia.png` | Estatística: tendência mensal do preenchimento. |
| 31 | `31_super_admin_estatistica_tabela.png` | Estatística: tabela de medidas por indicador. |
| 32 | `32_super_admin_assistente_inicio.png` | Assistente: campo de pergunta e perguntas prontas; responde por palavras-chave, sem IA generativa. |
| 33 | `33_super_admin_assistente_resposta.png` | Assistente respondendo quais equipes têm menor preenchimento de raça/cor, com gráfico, tabela e exportação para Excel. |
| 34 | `34_super_admin_rastreio_mlflow.png` | Rastreio no MLflow: os números da tela Risco conferidos com o treino registrado no MLflow, sete métricas iguais nos dois lugares. |
| 35 | `35_super_admin_consultas.png` | Consultas: indicadores por distrito a partir da visão do banco, com atendimentos por distrito e pretos e pardos observados ao lado da referência. |
| 36 | `36_super_admin_consultas_avancadas.png` | Consultas avançadas: as quatro consultas SQL da disciplina de Banco de Dados; na imagem, equipes ativas sem atendimento na janela escolhida. |
| 37 | `37_super_admin_validacao.png` | Validação: 26 testes por categoria, com a diferença em pontos percentuais e o p-valor de cada uma. |
| 38 | `38_super_admin_conciliacao.png` | Conciliação: números do relatório do professor ao lado dos obtidos dos órgãos oficiais. |

## Página Protótipo: API de importação

| Nº | Arquivo | Texto alternativo |
|---|---|---|
| 39 | `39_api_rotas.png` | Documentação da API do EquiDados: rotas de dados agregados e, em importação, as rotas de lotes (listar, enviar, publicar, reverter e descartar), todas protegidas por chave. |
| 40 | `40_api_enviar_lote.png` | Rota de envio de lote da API: recebe e valida o arquivo CSV desidentificado; nada é publicado até a chamada de publicar. |

## Página Protótipo: quais telas servem a cada área

As explicações por área reaproveitam as telas acima (mesmo arquivo, mesmo número).

| Área | Telas (Nº) |
|---|---|
| Machine Learning | 15, 16, 17, 18, 34 |
| Inferência Estatística | 26, 27, 28, 29, 30, 31, 37, 38 |
| Banco de Dados | 20, 21, 24, 23, 35, 36 |
| Cloud | nenhuma (a aplicação não tem tela sobre a nuvem, e as telas do Render e do Neon mostram dados da conta) |
| API de importação | 39, 40 |

## Observações

- O admin vê as mesmas 5 telas do Painel que o analista (01 a 18), mais Importar dados. O super admin vê tudo.
- O menu do analista (01) foi fotografado com o visitante do modo de desenvolvimento, que vê exatamente o mesmo menu.
- A tela Usuários (23) foi cortada antes da lista de usuários, que tem e-mails. A importação (20 e 21) não mostra o histórico de lotes, pelo mesmo motivo.
- A tela Estatística (29) foi fotografada com Deficiência × Raça/cor no gráfico de correlação.
