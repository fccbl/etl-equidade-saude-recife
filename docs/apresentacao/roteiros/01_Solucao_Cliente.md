# Roteiro 01: A solução e o cliente (≈ 10 min, 10 slides)

Público: Secretaria e professora. Foco no produto; técnica só o suficiente.

## Slide 1: Capa (0:30)
"Esta é a primeira de cinco apresentações. Aqui falamos do produto e do cliente. Estatística, machine learning, banco de dados e publicação têm apresentação própria."

## Slide 2: O problema (1:45)
"A política de equidade depende de o profissional perguntar e registrar no PEC: raça/cor, deficiência, orientação sexual e identidade de gênero. Campo em branco significa população invisível. A pergunta do projeto: onde o cadastro falha e quais equipes precisam de apoio antes que falhe. Priorizar equipes, nunca avaliar pessoas.
Um detalhe: orientação e gênero só são perguntados a partir de 10 anos. E não tínhamos dados reais do PEC, então usamos dados públicos (CNES, Censo 2022, Dados Recife) e uma base de dados estatísticos calibrada com eles."

## Slide 3: A solução (3:00)
"Da esquerda para a direita: as fontes entram por ETL num Postgres hospedado no Neon, com três esquemas, views, funções e triggers. Em cima do banco, o painel com login Google, mapas, estatística e consultas. E o Machine Learning, que calcula risco e um KPI justo, rastreado no MLflow e exibido na tela Risco.
Embaixo, o que sustenta: GitHub Actions testa a cada mudança, o Render publica painel, API, site e MLflow, e o Docker sobe todo o ML com um comando."

## Slide 4: Três fontes (4:00)
"Pública: CNES, IBGE e Dados Recife, que dão território e linha de base reais, mas não têm atendimentos. Dados estatísticos: 54 mil atendimentos sintéticos calibrados com PNS 2019 e Censo 2022, que alimentam estatística e ML. PEC: o dado real, importado em lotes validados. Ainda não há lote, é o próximo passo.
O seletor fica na barra lateral e há um aviso 'Dados SINTÉTICOS' em todas as telas com dados estatísticos. Nada do mock deve ser lido como estatística do Recife."

## Slide 5: Quem usa o quê (5:00)
"Três papéis. Analista: as cinco telas. Admin: mais a importação do PEC. Super admin: usuários, gestão de dados estatísticos e Modo técnico. O login é Google. A permissão é conferida na tela, de novo no servidor e de novo no banco. Toda alteração de papel fica registrada."

## Slide 6: Painel 1/3 (6:00)
"Visão geral: preenchimento por distrito. Equidade e qualidade: taxas por distrito e mês, com a raça/cor comparada ao Censo. Duas regras de leitura: barra mais cheia é melhor, e compare distritos pela taxa, não pela contagem. Taxas com poucos atendimentos aparecem marcadas como instáveis."

## Slide 7: Painel 2/3 (6:45)
"Mapas por distrito e por unidade, e Equipes, o ranking de quem tem menor preenchimento, para priorizar apoio. As faixas são as mesmas em tudo: Baixa abaixo de 50%, Moderada abaixo de 80% e Alta a partir de 80%."

## Slide 8: Painel 3/3, risco (8:00)
"A tela lê a última execução de ML gravada no banco; nada é treinado ali. Na execução 24, de 28/11, 83 das 415 equipes ficaram em risco alto para setembro de 2026. O AUC é 0,96, mas o modelo praticamente empata com a média histórica da equipe, e a tela diz isso. O controle negativo deu 0,51: sem desigualdade entre equipes, o modelo não acerta, o que mostra que o pipeline não vaza informação."

## Slide 9: Como o dado real entra (9:00)
"O admin envia o CSV do PEC; o sistema valida formato, campos e regras e aponta linha e campo dos erros; o lote aprovado entra na fonte PEC e o painel reflete. O Modo técnico, só para o super admin, libera estatística, assistente, consultas e validação, e o cliente nunca vê isso no menu."

## Slide 10: Limites e próximos passos (10:00)
"Limites: dados estatísticos, modelo de demonstração, poucos atendimentos por equipe e mês (de 8 a 25), e o plano gratuito do Render dorme e leva cerca de 1 minuto para acordar. Próximos passos: primeiro lote do PEC, refazer a previsão com dado real, definir administradores e rotina, e incluir deficiência como contexto da equipe."

## Perguntas prováveis
- **Por que o modelo empata com a média histórica?** No mock a desigualdade entre equipes é persistente por construção; o histórico basta. Com o PEC real pode mudar.
- **Quem garante que o dado estatístico é plausível?** Validação contra Censo e PNS (apresentação 2).
- **Dá para consumir sem o painel?** Sim, pela API (apresentação 5).
