# Roteiro 02: A estrutura de dados do projeto (≈ 10 min, 10 slides)

Público: professor de Inferência Estatística e turma. Segue os cinco itens pedidos pelo professor: geração dos dados e demonstração da metodologia, pipeline, bancos de dados, algoritmos de ML e outras soluções.

## Slide 1: Capa (0:30)
"Vamos apresentar a estrutura de dados do projeto, na ordem combinada: como os dados foram gerados e por que seguem a metodologia de Inferência Estatística, o pipeline, os bancos de dados, os algoritmos de Machine Learning e as outras soluções."

## Slide 2: Roteiro (1:15)
"O projeto ajuda a Secretaria a ver onde o cadastro de raça/cor, deficiência, orientação sexual e identidade de gênero falha, e quais equipes precisam de apoio. Como não temos o PEC real, os 54.406 atendimentos são dados estatísticos, calibrados com dados públicos. Eles não são estatística do Recife. São cinco blocos: geração, pipeline, bancos, algoritmos e outras soluções."

## Slide 3: Geração 1, dos resultados empíricos aos parâmetros (2:30)
"Nenhuma probabilidade é escrita à mão no gerador. Todas vivem num módulo único, `params/modelo_aula09.py`, versão aula09-2026.2. As fontes empíricas são: raça/cor do Censo 2022 do Recife; deficiência do Censo 2022, com a taxa por 17 faixas etárias; orientação sexual da PNS 2019, com um fator Recife sobre o Brasil; e gênero pela razão de sexo do Censo e por Spizzirri e colegas, 2021.
Onde a fonte não cobre, a suposição vira uma hipótese nomeada, de H1 a H10. Por exemplo, H1 diz que recusar informar gênero equivale a recusar orientação, com 3,4%, e H9 aplica proporções de adultos a quem tem 10 anos ou mais. Já H10, o efeito do tipo de profissional, é uma premissa sem fonte empírica; por isso o painel não compara profissionais. O módulo tem teste automático de que toda distribuição soma 1. Os dados imitam proporções, não pessoas."

## Slide 4: Geração 2, como o mock é sorteado (3:45)
"O território é real: 415 equipes ESF do CNES, em 8 distritos. O conteúdo, isto é, raça, gênero, orientação e deficiência, é sorteado com os parâmetros da aula 9; a orientação é condicionada ao perfil do gênero. Já o preenchimento, quem pergunta cada campo, é um modelo logístico com efeito de equipe, de distrito, de tipo de profissional e do mês. Separamos os dois de propósito: o que a pessoa é vem do Censo e da PNS, e quem pergunta vem da equipe e do profissional. Isso evita que um classificador só redescubra uma taxa fixa por equipe. O resultado são 54.406 atendimentos de 1º de janeiro a 28 de agosto de 2026, reproduzíveis: mesma semente e mesmas equipes dão o mesmo resultado."

## Slide 5: Geração 3, demonstração com Inferência Estatística (5:15)
"Para demonstrar que o dado sintético segue a metodologia da disciplina, comparamos com as referências do Censo 2022 e da PNS 2019. Por categoria: estimativa, intervalo de confiança de Wilson, teste z bilateral e uma tolerância. Se a referência é de 5% ou mais, aceitamos diferença de até 1 ponto percentual; abaixo de 5%, a referência precisa estar dentro do IC. Por variável: qui-quadrado de aderência.
Resultado: 26 testes, 1 fora da tolerância, Deficiência Auditiva, com p de cerca de 0,04. Isso é o esperado por acaso, porque 26 testes a 5% rejeitam cerca de 1,3 por sorte. Os 4 testes globais de qui-quadrado não rejeitam. E mostramos sempre a diferença em pontos percentuais junto do p-valor, porque com n grande significativo não é o mesmo que importante."

## Slide 6: Pipeline (6:15)
"O fluxo, da origem ao consumo: as fontes públicas (CNES, IBGE, Dados Recife) e o mock entram por ETL, e o PEC, no futuro, por importação em lotes validados. Tudo vai para um Postgres no Neon, com três esquemas de mesmo contrato de views. Painel, API, site e ML leem essas views, e o ML grava as previsões de volta no banco. No fim, a decisão: qual equipe apoiar. Em volta disso, mais de 390 testes automáticos rodam a cada mudança no GitHub Actions, e o Render reconstrói os serviços em 3 a 5 minutos."

## Slide 7: Bancos de dados (7:15)
"Escolhemos Postgres porque o problema é relacional (território, equipe, pessoa, atendimento) e precisávamos de views, funções, procedures e triggers. O SQL é escrito à mão, sem ORM. O Neon dá Postgres serverless gratuito, com branches, que são cópias da produção para testar sem risco, e com logins separados para leitura e importação. Há três esquemas com o mesmo contrato: `api` para dados públicos, `mock` para os dados estatísticos e `pec` para o dado real, que é sensível. O esquema `app` guarda usuários, importações, execuções de ML e chaves. O MLflow guarda experimentos e modelos, mas a tela Risco lê o resultado oficial do Postgres."

## Slide 8: Algoritmos de ML (8:30)
"O problema é uma classificação binária por equipe e mês: quais equipes terão índice abaixo de 50% no mês seguinte. Testamos seis modelos: regressão logística, árvore, KNN, Random Forest, AdaBoost e gradient boosting, com validação cruzada temporal, que treina no passado e testa no futuro. A logística fica com AUC 0,964 ± 0,003, Random Forest 0,961, AdaBoost 0,957, gradient boosting 0,954, KNN 0,936 e árvore 0,806. Com busca de hiperparâmetros, todos empatam entre 0,956 e 0,965. Por isso escolhemos a logística, por simplicidade e interpretabilidade, e fizemos essa escolha antes de olhar o teste."

## Slide 9: ML, resultado honesto, KPI justo e MLflow (9:30)
"No teste de julho e agosto, a média histórica da própria equipe tem AUC 0,966, a logística 0,964 e a persistência 0,943. O modelo não supera um método simples, porque no mock a desigualdade entre equipes é persistente por construção. O controle negativo dá 0,51, o que mostra que o pipeline não vaza informação. O KPI justo compara cada equipe com o esperado para o seu contexto, com intervalo de confiança de 95%; no mock, o ranking quase não muda. O MLflow guarda 5 experimentos e 3 modelos no registro, e o treino grava execução e previsões no Postgres com o run id. Conclusão: demonstramos a técnica; com o PEC real o resultado pode ser outro."

## Slide 10: Outras soluções e limites (10:00)
"Além do modelo, temos o painel com 5 telas e um Modo técnico, a API /v1 com chave e escopos, um site que lê só a API, o MLflow no Render e o Docker Compose para rodar o ML localmente. Também há um assistente de perguntas que não usa IA generativa: ele reconhece a pergunta por palavras-chave e roda uma consulta pronta sobre as views agregadas. Não desenvolvemos servidor MCP. Limites: dado sintético, de 8 a 25 atendimentos por equipe e mês, e correlação não é causalidade. Obrigado."

## Perguntas prováveis
- **Como sabem que o mock segue a metodologia?** Slide 5: Wilson, teste z com tolerância e qui-quadrado; 26 testes, 1 fora (esperado por acaso), 4 globais não rejeitam.
- **De onde vêm as proporções?** Censo 2022, PNS 2019 e Spizzirri et al. 2021, num módulo único, com 9 hipóteses nomeadas.
- **Por que 1 teste fora não invalida?** 26 testes a 5%: espera-se cerca de 1,3 por acaso.
- **Por que a logística se a média histórica ganha?** Simplicidade e interpretabilidade, escolhida antes de ver o teste; no mock o histórico basta.
- **Por que Postgres e não outro banco?** Problema relacional e necessidade de views, funções, procedures e triggers.
- **Existe servidor MCP?** Não; o assistente usa consultas prontas.
