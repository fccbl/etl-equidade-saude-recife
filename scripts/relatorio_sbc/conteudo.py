"""Conteudo do artigo (formato SBC) do projeto EquiDados. Marcacao: <b>, <i>, <c> (codigo). Blocos:
  ("h1", texto) ("h2", texto) ("p", texto) ("fig", arquivo, legenda, largura_cm) ("tab", id, legenda) ("ref", texto)
As tabelas ("tab") sao montadas em gerar.py a partir dos CSVs de ml/data/resultados/ (numeros exatos, sem digitar)."""

TITULO = "EquiDados: priorização de equipes de Saúde da Família pelo preenchimento de campos de equidade com aprendizado de máquina"
AUTORES = ["Anna Clara F.", "Fabiana Lima", "José Bruno", "Felipe Saraiva", "Rodrigo Aguiar"]   # autores do artigo de ML (decisão do grupo)
INSTITUICAO = ["CESAR School", "Recife, PE — Brasil"]
EMAILS = []   # o grupo preferiu identificar os autores só pelos nomes, sem e-mails

ABSTRACT = ("This paper presents EquiDados, a machine learning solution that helps the Recife Health Secretariat prioritize Family Health "
            "teams by how completely they record race/color, disability, sexual orientation and gender identity. We predict whether a team's "
            "composite completeness index falls below 50% next month, using synthetic encounters over the 415 real teams of the national "
            "facility registry. KNN, decision tree, random forest, AdaBoost, logistic regression and gradient boosting are compared under "
            "temporal holdout and cross-validation, grid and random search, and MLflow. All reach an AUC of 0.957 to 0.965 and "
            "none beats the team's historical mean (0.966). We also propose a context-adjusted fair KPI.")

RESUMO = ("Este artigo apresenta o EquiDados, uma solução de aprendizado de máquina que ajuda a Secretaria de Saúde do Recife a priorizar "
          "equipes de Saúde da Família pelo preenchimento de raça/cor, deficiência, orientação sexual e identidade de gênero. Prevê-se se o "
          "índice composto da equipe ficará abaixo de 50% no mês seguinte, com atendimentos sintéticos sobre as 415 equipes reais do CNES. "
          "KNN, árvore, Random Forest, AdaBoost, regressão logística e gradient boosting são comparados com holdout e validação cruzada "
          "temporais, Grid e Random Search e MLflow. Todos atingem AUC de 0,957 a 0,965 e nenhum supera a média histórica "
          "da equipe (0,966). Propomos ainda um KPI justo ajustado ao contexto.")

BLOCOS = [
    ("h1", "1. Introdução"),
    ("p", "A Atenção Primária à Saúde é a porta de entrada do Sistema Único de Saúde (SUS) e o lugar onde se registra, em cada atendimento, quem é a "
          "pessoa atendida. No Prontuário Eletrônico do Cidadão (PEC) do e-SUS APS, esse registro inclui raça/cor, deficiência, orientação sexual e "
          "identidade de gênero. Sem esses campos preenchidos, a gestão não consegue medir desigualdades de acesso nem verificar se as políticas "
          "de equidade chegam a quem deveriam. O preenchimento, portanto, não é burocracia: é a condição para enxergar a população que se quer atender."),
    ("p", "A Secretaria de Saúde do Recife, que organiza a rede em oito distritos sanitários, propôs ao Projeto 3 da CESAR School o desafio de integrar "
          "e analisar esses dados. Uma necessidade que surgiu da conversa com a gestão é objetiva: saber, hoje, <b>qual equipe tem o menor percentual "
          "de preenchimento</b>, porque isso se tornará um indicador (KPI) acompanhado pelo gestor. Um KPI desse tipo só é aceitável se for <b>justo</b>: "
          "equipes com mais agentes comunitários de saúde (ACS), mais crianças ou poucos atendimentos têm índices mais baixos ou mais ruidosos por "
          "razões de contexto, e não de desempenho."),
    ("p", "Este trabalho responde a essa necessidade com aprendizado de máquina e práticas de MLOps. Propomos prever quais equipes terão baixo "
          "preenchimento no mês seguinte, comparamos seis modelos com validação adequada a dados temporais, avaliamos se eles superam o que a gestão "
          "já poderia fazer olhando o histórico da equipe e propomos um KPI que desconta o contexto. Toda a solução é reprodutível: os dados de "
          "ML ficam no repositório, os experimentos são rastreados no MLflow e a pilha completa sobe com um único comando do Docker Compose."),
    ("p", "Um aviso importante orienta a leitura de todo o texto: <b>os dados de atendimento usados aqui são sintéticos</b>. O dado real do PEC é "
          "protegido pela Lei Geral de Proteção de Dados [Brasil 2018] e ainda não foi importado ao projeto. Os números mostram o funcionamento e o "
          "rigor da técnica; eles <b>não são um achado sobre o Recife</b>."),

    ("h1", "2. Problema e objetivos"),
    ("h2", "2.1. O problema"),
    ("p", "Dado, para cada equipe de Saúde da Família e para cada mês t, o histórico de atendimentos até t, prever se o <b>índice composto de "
          "preenchimento</b> da equipe no mês t+1 ficará abaixo de 50%. O índice composto é a média das taxas de pergunta de quatro campos: raça/cor, "
          "deficiência, orientação sexual e identidade de gênero. O limite de 50% corresponde à faixa <i>Baixa</i> da função "
          "<c>fn_classificar_completude</c> do banco de dados do projeto (Baixa abaixo de 50%, Moderada abaixo de 80%, Alta a partir de 80%)."),
    ("p", "Três regras de qualidade definem o índice. Primeiro, <b>campo vazio é diferente de “Não”</b>: na orientação sexual e na identidade de "
          "gênero, a resposta “não deseja informar” conta como preenchida, pois o indicador mede se a equipe <i>perguntou</i>. Segundo, orientação e "
          "gênero só valem para pessoas de 10 anos ou mais, regra da Secretaria imposta por <i>trigger</i> no banco. Terceiro, deficiência só é "
          "perguntada a partir de 2 anos, como na base do Censo."),
    ("h2", "2.2. Objetivo geral"),
    ("p", "Desenvolver e avaliar, com rigor metodológico e de forma reprodutível, uma solução de aprendizado de máquina que ajude a gestão a "
          "priorizar equipes com baixo preenchimento dos campos de equidade."),
    ("h2", "2.3. Objetivos específicos"),
    ("p", "(i) Realizar a análise exploratória dos dados e construir visualizações interpretadas; (ii) definir uma estratégia de validação adequada à "
          "natureza temporal dos dados e justificá-la; (iii) treinar e comparar KNN, árvore de decisão, Random Forest, AdaBoost, regressão logística e "
          "gradient boosting, com busca de hiperparâmetros; (iv) comparar os modelos com <i>baselines</i> simples; (v) propor um KPI de preenchimento "
          "justo com o contexto da equipe; (vi) rastrear os experimentos e os modelos com MLflow; (vii) disponibilizar um dashboard interativo e "
          "uma solução conteinerizada com Docker."),

    ("h1", "3. Trabalhos relacionados"),
    ("p", "Esta seção apresenta a pesquisa documental (<i>desk research</i>) que sustenta as decisões do trabalho. Reunimos o contexto de saúde e de "
          "políticas públicas, a literatura sobre incompletude de dados em saúde, o problema do viés em algoritmos de saúde e os fundamentos de "
          "validação, busca de hiperparâmetros, estimação e MLOps usados no método."),
    ("h2", "3.1. Incompletude de raça/cor e campos de equidade nos sistemas de saúde"),
    ("p", "A incompletude do quesito raça/cor nos sistemas de informação em saúde brasileiros é um problema documentado. [Souza et al. 2024] analisaram "
          "a tendência temporal da incompletude desse registro entre 2009 e 2018 em vários sistemas nacionais e concluíram que, em geral, a "
          "qualidade do preenchimento era ruim, com tendência de queda da incompletude ao longo do período e exceções pontuais. Estudos desse "
          "tipo mostram duas coisas relevantes para nós: a qualidade do registro varia muito entre sistemas e entre territórios, e medir o "
          "preenchimento é pré-requisito para qualquer análise de desigualdade racial em saúde. Nosso trabalho se diferencia por agir no "
          "nível da <b>equipe</b> de Atenção Primária, a unidade que a gestão consegue apoiar, e por incluir também deficiência, orientação "
          "sexual e identidade de gênero."),
    ("h2", "3.2. Políticas de equidade no SUS"),
    ("p", "A Política Nacional de Saúde Integral da População Negra foi instituída pela Portaria GM/MS nº 992, de 13 de maio de 2009, e reconhece o "
          "racismo e as desigualdades étnico-raciais como determinantes sociais da saúde [Brasil 2009]. A Política Nacional de Saúde Integral de "
          "Lésbicas, Gays, Bissexuais, Travestis e Transexuais foi instituída pela Portaria GM/MS nº 2.836, de 1º de dezembro de 2011, com o objetivo "
          "de promover a saúde integral dessa população e reduzir desigualdades no SUS [Brasil 2011]. Ambas dependem de dados para serem "
          "monitoradas, o que dá ao preenchimento dos campos de equidade o papel de infraestrutura das políticas."),
    ("h2", "3.3. Algoritmos de saúde e viés"),
    ("p", "[Obermeyer et al. 2019] mostraram que um algoritmo amplamente usado para priorizar pacientes subestimava a necessidade de pacientes negros "
          "porque previa <i>custo</i> em vez de <i>necessidade de saúde</i>: como se gasta menos com pacientes negros em igual necessidade, o "
          "algoritmo concluía, erroneamente, que eles eram mais saudáveis. A lição é que a escolha do alvo e do proxy pode introduzir viés. "
          "Isso motiva duas decisões deste trabalho: o alvo é definido pela própria regra de negócio da Secretaria (índice composto abaixo de "
          "50%), e o KPI é desenhado para <b>descontar o contexto</b> em vez de punir a equipe por ele. Também motiva a ressalva de que o modelo "
          "prioriza <b>equipes</b>, nunca pessoas."),
    ("h2", "3.4. Validação com dados temporais"),
    ("p", "A validação cruzada com sorteio aleatório assume observações independentes e igualmente distribuídas, o que não vale quando há ordem "
          "temporal. [Bergmeir e Benítez 2012] discutem o uso de validação cruzada na avaliação de preditores de séries temporais, e "
          "[Cerqueira et al. 2020] comparam métodos de estimação de desempenho em 174 séries reais e em séries sintéticas, concluindo que, para séries "
          "não estacionárias, os métodos <i>out-of-sample</i> (<i>holdout</i> repetido em vários períodos de teste) dão as estimativas mais "
          "precisas. Além disso, o vazamento de informação do futuro para o treino é uma das principais fontes de resultados enganosos em mineração "
          "de dados [Kaufman et al. 2012]. Adotamos, por isso, <i>holdout</i> temporal e validação cruzada de janela expansível, em que o treino "
          "fica sempre antes da validação."),
    ("h2", "3.5. Busca de hiperparâmetros"),
    ("p", "[Bergstra e Bengio 2012] mostram que a busca aleatória de hiperparâmetros é mais eficiente que a busca em grade, porque, em geral, poucos "
          "hiperparâmetros importam de fato para cada problema, e a grade gasta a maior parte do esforço em combinações que variam os irrelevantes. "
          "Usamos busca em grade quando o espaço é pequeno (KNN, árvore e regressão logística) e busca aleatória quando é grande (Random Forest, "
          "AdaBoost e gradient boosting)."),
    ("h2", "3.6. Modelos e métricas"),
    ("p", "Os modelos comparados são clássicos: vizinhos mais próximos [Cover e Hart 1967], árvores de decisão [Breiman et al. 1984], Random Forest "
          "[Breiman 2001], AdaBoost [Freund e Schapire 1997], regressão logística [Hosmer et al. 2013] e <i>gradient boosting</i> [Friedman 2001], todos "
          "na implementação do scikit-learn [Pedregosa et al. 2011]. Como a classe positiva é minoritária (cerca de 24%), usamos a área sob a curva "
          "ROC [Fawcett 2006], a área sob a curva precisão-revocação [Saito e Rehmsmeier 2015] e o escore de Brier [Brier 1950], que mede a qualidade "
          "da probabilidade prevista. Intervalos de confiança de proporções usam o método de Wilson [Wilson 1927] e o intervalo da AUC usa "
          "<i>bootstrap</i> [Efron 1979], sorteando equipes inteiras porque as linhas de uma mesma equipe não são independentes."),
    ("h2", "3.7. Encolhimento e estimação empírica Bayes"),
    ("p", "Estimar o efeito de cada equipe com poucos dados produz valores extremos e instáveis. A estimação empírica Bayes de James-Stein, "
          "apresentada por [Efron e Morris 1973], puxa as estimativas individuais em direção à média geral na medida da incerteza de cada uma, e tem "
          "desempenho melhor que a estimativa individual quando há muitas unidades. Usamos essa ideia no KPI justo: equipes com pouco dado "
          "têm o seu desvio encolhido em direção a zero."),
    ("h2", "3.8. MLOps e reprodutibilidade"),
    ("p", "O MLflow [Zaharia et al. 2018] oferece rastreamento de experimentos (parâmetros, métricas e artefatos), empacotamento de modelos e um "
          "registro de modelos, cobrindo as lacunas de reprodutibilidade típicas do ciclo de vida de aprendizado de máquina. Conteinerização com "
          "Docker [Merkel 2014] garante o mesmo ambiente de execução em qualquer máquina. Usamos ambos para que quem avalia o trabalho consiga "
          "reproduzi-lo sem acesso ao banco de dados do projeto."),

    ("h1", "4. Material e método"),
    ("h2", "4.1. Dados"),
    ("p", "<b>Território real.</b> As 415 equipes de Saúde da Família (ESF) ativas do Recife e as unidades a que pertencem vêm do Cadastro Nacional de "
          "Estabelecimentos de Saúde (CNES), junto com o distrito sanitário de cada unidade. Esses dados são públicos."),
    ("p", "<b>Atendimentos sintéticos.</b> O dado real de atendimento (PEC) é sigiloso. Geramos 54.406 atendimentos fictícios de janeiro a agosto de "
          "2026 sobre as 415 equipes reais, com proporções de raça/cor, deficiência e orientação sexual calibradas no Censo 2022 [IBGE 2022], na "
          "Pesquisa Nacional de Saúde 2019 [IBGE 2020] e em Spizzirri et al. [2021] para identidade de gênero. Cada equipe tem um nível próprio de "
          "preenchimento e há efeitos do distrito, do mês (o preenchimento melhora ao longo do tempo) e do tipo de profissional, o "
          "que torna o problema aprendível. A geração usa semente fixa e é inteiramente reprodutível. Cada atendimento tem equipe, distrito, "
          "data, tipo de atendimento, tipo de profissional, idade e os campos da ficha (Tabela 1). O efeito do profissional (ACS perguntam menos "
          "que enfermeiros e médicos) é uma <b>premissa da simulação, sem fonte empírica</b>: nenhum dado público do Recife informa quem "
          "pergunta mais. Ela está registrada como a hipótese H10 no módulo de parâmetros e, por isso, o aplicativo não mostra comparações "
          "por tipo de profissional."),
    ("tab", "t_dados", "Principais variáveis do conjunto de atendimentos sintéticos"),
    ("p", "<b>Painel equipe × mês.</b> Para a modelagem, os atendimentos são agregados em um painel com uma linha por equipe e mês t. As variáveis usam "
          "<b>somente informação até t</b>: índice do mês, índice do mês anterior, média histórica e média dos três últimos meses; taxas históricas de "
          "cada campo; volume do mês e médio; proporção histórica de atendimentos de ACS e de idosos; índice do mês no calendário e indicadores de "
          "distrito. O alvo é o índice de t+1 abaixo de 0,50. O painel tem 2.905 linhas (415 equipes em 7 meses), das quais 2.490 têm alvo conhecido; as "
          "415 do último mês (agosto) não têm alvo, pois são justamente as equipes cujo mês seguinte se quer prever."),
    ("h2", "4.2. Arquitetura da solução"),
    ("p", "O projeto completo tem um banco PostgreSQL (Neon) com quatro esquemas (<c>api</c>, <c>mock</c>, <c>pec</c> e <c>app</c>) e migrações versionadas, "
          "um aplicativo Streamlit com login e CRUD, uma API de leitura e importação e esta camada de ML. O módulo de ML foi desenhado para rodar "
          "<b>sem banco</b>: o conjunto de dados de ML fica em <c>ml/data/</c> e é regenerável com um comando. Isso permite que a avaliação do "
          "trabalho seja feita sem acesso a segredos. O código de ML fica em <c>ml/</c>: construção do painel, treino e avaliação, comparação "
          "de modelos, KPI justo e rastreamento."),
    ("p", "<b>Orquestração da ingestão e da preparação.</b> Os dados passam por etapas encadeadas, cada uma com um comando. (i) <b>Ingestão:</b> "
          "<c>src/etl/atualizar_api.py</c> extrai oito conjuntos públicos (CNES, IBGE e Dados Recife) para a camada bruta (<c>data/bronze</c>) e "
          "<b>valida antes de aceitar</b>: arquivo vazio, JSON inválido, queda de mais de 10% dos registros ou, no detalhe do CNES, menos de 98% do "
          "esperado fazem o arquivo ser rejeitado, e o anterior continua valendo; conteúdo idêntico é marcado como sem mudança. Cada execução fica "
          "registrada no banco. (ii) <b>Agendamento:</b> um fluxo do GitHub Actions roda a ingestão todo dia 5 do mês, e outro confere toda "
          "segunda-feira se algum conjunto passou da idade máxima (45 dias para o CNES; 365 para Censo e Dados Recife). (iii) <b>Geração:</b> "
          "<c>ml/exportar_dataset.py</c> lê as equipes ativas do CNES e gera os atendimentos sintéticos com semente fixa. (iv) <b>Preparação:</b> "
          "<c>ml/painel.py</c> agrega os atendimentos no painel equipe × mês, com as variáveis calculadas só com o passado, e trata os faltantes "
          "dentro dos <i>pipelines</i> de modelagem. (v) <b>Treino e registro:</b> <c>ml/executar.py</c> treina, grava o resultado no banco e "
          "registra no MLflow. Na construção da imagem Docker do MLflow, <c>ml/semear_mlflow.py</c> repete a geração, a preparação e o treino "
          "sem banco, registrando direto no MLflow."),
    ("h2", "4.3. Análise exploratória"),
    ("p", "A análise exploratória (notebook <c>01_eda.ipynb</c>) documenta a leitura dos dados, o dicionário, as regras de tratamento, as estatísticas "
          "descritivas e oito visualizações, cada uma acompanhada de interpretação. Os resultados estão na Seção 5.1."),
    ("h2", "4.4. Estratégia de validação"),
    ("p", "Os dados têm ordem temporal e dependência por equipe (veremos que o índice de um mês correlaciona 0,87 com o do mês seguinte). Isso define "
          "toda a estratégia, resumida na Tabela 2. O <i>holdout</i> temporal reserva os dois últimos meses-alvo (julho e agosto) como teste final: "
          "o modelo nunca os vê, nem para escolher hiperparâmetros. Dentro do treino (março a junho), a validação cruzada de janela expansível "
          "treina em meses até m e valida em m+1, gerando três dobras. A {F:mod_validacao} mostra as divisões."),
    ("tab", "t_validacao", "Estratégia de validação e justificativa"),
    ("fig", "mod_validacao.png", "Meses-alvo em cada divisão: o treino fica sempre antes da validação e o <i>holdout</i> depois de tudo que foi usado para escolher o modelo.", 12.5),
    ("p", "O <i>leave-one-out</i> foi descartado deliberadamente. Com cerca de 1.700 linhas de treino e dependência por equipe, deixar uma linha de fora "
          "mantém no treino as demais linhas da mesma equipe, o que é vazamento, e exigiria cerca de 1.700 treinos sem ganho de informação. "
          "A regra de decisão foi fixada <b>antes</b> de olhar o teste: o modelo escolhido é o de maior AUC médio na validação cruzada."),
    ("h2", "4.5. Modelos, baselines e busca de hiperparâmetros"),
    ("p", "Foram treinados quatro modelos da lista da disciplina (KNN, árvore de decisão, Random Forest e AdaBoost) e dois adicionais (regressão "
          "logística e <i>gradient boosting</i>). Todos estão em <i>pipelines</i> com imputação pela mediana e, para KNN e regressão logística, padronização. "
          "Os espaços de busca e o tipo de busca estão na Tabela 3, sempre sobre as mesmas dobras temporais e com AUC como métrica de escolha."),
    ("tab", "t_modelos", "Modelos, tipo de busca e espaço de hiperparâmetros"),
    ("p", "Três <i>baselines</i> servem de régua. A <b>prevalência</b> prevê a mesma probabilidade para todas as equipes (sem informação). A "
          "<b>persistência</b> usa o risco como um menos o índice do último mês. A <b>média histórica</b> usa um menos a média do índice da própria "
          "equipe até o mês. Qualquer modelo útil precisa vencer esses baselines, não apenas o acaso."),
    ("h2", "4.6. Métricas e incerteza"),
    ("p", "Reportamos AUC, AUC precisão-revocação, escore de Brier e, por refletir a decisão de gestão, <b>revocação e precisão no top 20%</b>: a "
          "gestão consegue apoiar cerca de 20% das equipes por mês, parâmetro de capacidade e não dado. O intervalo de 95% do AUC no <i>holdout</i> "
          "vem de 300 reamostras <i>bootstrap</i> que sorteiam equipes inteiras com reposição. Acurácia não é usada: com cerca de 24% de positivos, "
          "ela seria enganosa."),
    ("h2", "4.7. KPI justo"),
    ("p", "O KPI compara cada equipe com o preenchimento <b>esperado para o seu contexto</b>. O método tem quatro passos. (1) Uma regressão linear no nível "
          "equipe-mês relaciona o índice composto a variáveis de contexto: proporção de atendimentos de ACS, de pessoas com 60 anos ou mais e de "
          "menores de 10 anos, logaritmo do volume e tendência do mês. A equipe não entra no modelo, de modo que o que sobra (o resíduo) é o efeito "
          "da equipe. (2) O resíduo da equipe é a média dos resíduos mensais ponderada pelo volume. (3) Aplica-se encolhimento empírico Bayes: o "
          "resíduo é multiplicado por um fator B = V / (V + τ²/n), entre 0 e 1, em que V é a variância verdadeira entre equipes, τ² a variância por "
          "atendimento e n o total de atendimentos da equipe; equipes com pouco dado têm B menor e são puxadas para zero. (4) A situação é “abaixo do esperado” apenas se o intervalo de "
          "95% inteiro fica abaixo de zero, “acima” se fica acima e “dentro do esperado” nos demais casos."),
    ("h2", "4.8. Rastreamento com MLflow"),
    ("p", "Os resultados são gravados em cinco experimentos do MLflow (Tabela 8): validação cruzada, busca de hiperparâmetros, avaliação no "
          "<i>holdout</i>, KPI justo e o <i>pipeline</i> que alimenta o painel do aplicativo. Cada execução registra parâmetros, métricas, artefatos "
          "e modelos; o modelo escolhido pela validação cruzada vai para o <i>Model Registry</i> como <c>equidados-risco-melhor</c>, com assinatura "
          "de entrada e saída."),
    ("h2", "4.9. Dashboard, contêineres e reprodutibilidade"),
    ("p", "O dashboard da solução é o próprio aplicativo EquiDados (Streamlit, com login), que lê o resultado do modelo gravado no banco. Como o "
          "aplicativo depende de banco e de credenciais, existe também uma versão de ML que roda sem banco, lendo os resultados pré-calculados, "
          "para a avaliação ser reproduzida sem segredos. Um arquivo <c>docker-compose.yml</c> sobe três serviços: o "
          "servidor MLflow, já populado com os experimentos ao construir a imagem, o dashboard e o JupyterLab com os notebooks. Um único comando, "
          "<c>docker compose up --build</c>, reproduz o ambiente. Há ainda testes automatizados executados a cada <i>push</i> em integração contínua."),
    ("h2", "4.10. Considerações éticas"),
    ("p", "Orientação sexual, identidade de gênero, raça/cor e deficiência são dados pessoais sensíveis pela Lei nº 13.709/2018 [Brasil 2018]. O projeto "
          "adota: dados sintéticos nesta fase; análise sobre <b>equipes</b> e agregados, nunca sobre pessoas; piso de 30 registros para exibir taxas; "
          "ausência de identificadores nas bases de ML; e barreira de entrada que recusa arquivos com colunas de CPF, nome ou contato na importação "
          "de dados reais. O modelo prioriza apoio e capacitação de equipes e não deve ser usado para avaliar profissionais individualmente."),

    ("h1", "5. Resultados"),
    ("h2", "5.1. Análise exploratória"),
    ("p", "O conjunto tem 54.406 atendimentos de 415 equipes em oito distritos, entre 1º de janeiro e 28 de agosto de 2026, com média de 16,4 atendimentos "
          "por equipe e mês (de 8 a 25) e idade média de 40,6 anos. A {F:eda_campos} mostra que raça/cor (74,5%) e deficiência (76,3%) são perguntadas em cerca de "
          "três quartos dos atendimentos, enquanto orientação sexual (47,6%) e identidade de gênero (47,8%), entre pessoas de 10 anos ou mais, ficam "
          "abaixo da metade. Como o índice composto é a média dos quatro campos, esses dois campos são os que mais o puxam para baixo."),
    ("fig", "eda_campos.png", "Taxa de preenchimento (pergunta) por campo da ficha.", 11),
    ("p", "O índice composto da equipe-mês tem média de 0,62 (desvio-padrão 0,17, de 0,10 a 1,00) e mediana de 0,63; 24,3% das equipes-mês estão "
          "na faixa Baixa. Há tendência temporal clara ({F:eda_evolucao}): o índice médio sobe de 59,3% em fevereiro para 65,5% em agosto e a parcela de equipes "
          "na faixa Baixa cai de 29,2% para 19,0%. Isso tem uma consequência metodológica direta: <b>a validação não pode misturar meses ao acaso</b>."),
    ("fig", "eda_evolucao.png", "Evolução mensal do índice médio (eixo esquerdo) e da parcela de equipes abaixo de 50% (eixo direito).", 12),
    ("p", "O distrito importa, mas explica pouco ({F:eda_distrito}): as médias vão de 0,53 (distrito 06) a 0,68 (distrito 07), com 05 e 07 liderando, porém a "
          "dispersão <i>dentro</i> de cada distrito é grande e as caixas se sobrepõem. Um KPI por distrito esconde, portanto, o que acontece por "
          "equipe, e a priorização deve ser feita na equipe."),
    ("fig", "eda_distrito.png", "Índice composto por distrito sanitário, ordenado pela mediana.", 12),
    ("p", "O tipo de profissional pesa bastante ({F:eda_profissional}). Os ACS fazem 60,2% dos atendimentos e perguntam menos em todos os campos: raça/cor 68,5% contra "
          "82,8% do enfermeiro e 85,2% do médico; orientação sexual 39,7% contra 58,3% e 61,6%. Uma equipe com mais ACS tende a ter índice menor "
          "sem que isso seja desempenho pior, o que justifica o ajuste de contexto do KPI."),
    ("fig", "eda_profissional.png", "Taxa de pergunta por campo e tipo de profissional.", 12),
    ("p", "A persistência é muito alta ({F:eda_persistencia}): a correlação entre o índice de um mês e o do seguinte é 0,87. Equipes que preenchem mal continuam "
          "preenchendo mal. Isso torna o histórico da própria equipe um previsor muito forte e exige comparar qualquer modelo com os baselines de "
          "persistência e média histórica."),
    ("fig", "eda_persistencia.png", "Índice no mês t contra o índice no mês t+1, por equipe (r = 0,87).", 8.5),
    ("p", "A matriz de correlação ({F:eda_correlacao}) mostra que as variáveis de índice (do mês, do mês anterior, média histórica e média dos três últimos "
          "meses) são muito correlacionadas entre si (0,87 a 0,99) e negativamente com o alvo (−0,67 a −0,70). Volume, proporção de ACS e proporção "
          "de idosos quase não se correlacionam com o alvo no nível da equipe. Essa multicolinearidade recomenda modelos regularizados ou baseados "
          "em árvores e seleção de variáveis feita apenas no treino. O alvo vale 1 em 23,5% das equipes-mês rotuladas (584 de 2.490), um desbalanceamento "
          "moderado que justifica usar AUC e métricas de ranking em vez de acurácia."),
    ("fig", "eda_correlacao.png", "Correlação de Pearson entre as variáveis do painel e o alvo.", 11),
    ("p", "Por fim, a taxa de deficiência cresce com a idade nesta versão dos dados sintéticos (de 2,8% nos 0 a 9 anos a 29,7% a partir dos 60), na "
          "mesma direção do Censo 2022, pois o gerador a sorteia pela faixa etária. Ainda assim, a deficiência não é usada como alvo nem como "
          "variável preditora; incluí-la como contexto da equipe fica como trabalho futuro."),

    ("h2", "5.2. Validação cruzada e busca de hiperparâmetros"),
    ("p", "A Tabela 4 compara cada modelo com hiperparâmetros padrão e depois da busca. A busca ajuda muito a árvore de decisão (de 0,806 para 0,956, "
          "pois uma árvore sem limite de profundidade decora o treino) e o KNN (de 0,936 para 0,963, com mais vizinhos). Nos modelos que já partem "
          "bem, o ganho é de poucos milésimos. O resultado principal é outro: <b>depois da busca, os seis modelos ficam entre 0,956 e 0,965 de AUC</b>, "
          "uma diferença menor que o desvio entre dobras. Na prática, não há vencedor claro."),
    ("tab", "t_cv", "AUC médio na validação cruzada temporal: hiperparâmetros padrão e após a busca"),
    ("fig", "mod_cv_busca.png", "Efeito da busca de hiperparâmetros sobre o AUC médio da validação cruzada temporal (barras de erro: desvio entre dobras).", 12.5),
    ("p", "As 75 combinações testadas mostram que Random Forest, <i>gradient boosting</i> e regressão logística são estáveis (faixa de, no máximo, 0,007 de "
          "AUC), KNN e AdaBoost variam moderadamente (0,03 e 0,015) e a árvore varia muito (de 0,87 a 0,96, conforme profundidade e tamanho "
          "mínimo da folha). O modelo de maior AUC médio na validação cruzada foi a <b>regressão logística</b> (C = 0,01, forte regularização), escolhida "
          "antes de olhar o <i>holdout</i>."),
    ("h2", "5.3. Avaliação no holdout temporal"),
    ("p", "A Tabela 5 e a {F:mod_holdout} trazem o desempenho nos dois meses de teste. Os seis modelos ficam entre 0,957 e 0,965 de AUC, e <b>todos os "
          "intervalos de confiança se sobrepõem, inclusive com o da média histórica da própria equipe (0,966)</b>. A persistência do último mês é pior "
          "(0,943). A conclusão honesta é que <b>nenhum modelo supera o baseline de média histórica</b> neste conjunto de dados. O modelo "
          "escolhido pela validação cruzada fica a 0,002 da média histórica, o que é ruído."),
    ("tab", "t_holdout", "Desempenho no <i>holdout</i> temporal (julho e agosto de 2026); * modelo escolhido pela validação cruzada"),
    ("fig", "mod_holdout.png", "AUC no <i>holdout</i> com intervalo de 95% por <i>bootstrap</i> de equipes (cinza: baselines; vermelho: modelo escolhido).", 13),
    ("p", "O que um modelo com AUC igual ao baseline simples entrega? Entrega uma <b>probabilidade</b> calibrável e uma lista priorizada com a mesma "
          "revocação (0,801 no top 20%, contra 0,795 da média histórica), mas <b>não encontra equipes que o histórico não mostre</b>. Isso é esperado "
          "neste conjunto, em que o gerador dá a cada equipe um nível persistente; no PEC real a persistência pode ser menor e o modelo, mais útil."),
    ("h2", "5.4. Calibração e importância das variáveis"),
    ("p", "A calibração (Tabela 6 e {F:mod_calibracao}) mostra <b>superestimação do risco nas faixas intermediárias</b> (previsto 26,1% e observado 18,1% na quarta "
          "faixa), enquanto no topo a probabilidade é confiável (previsto 76,1%, observado 77,7%). A causa é a <b>deriva temporal</b>: a prevalência do "
          "alvo cai de 25,5% no treino para 19,4% no teste, porque o preenchimento melhora, e o modelo foi treinado em um período pior. Em uso real a "
          "calibração precisa ser refeita periodicamente. Na importância por permutação, nenhuma variável isolada derruba o AUC mais de 0,007 "
          "(<c>raca_hist</c>, <c>comp_hist</c>, <c>defi_hist</c>): as variáveis de histórico dividem o mesmo sinal, e embaralhar uma só é compensado pelas outras."),
    ("tab", "t_calibracao", "Calibração do modelo escolhido no <i>holdout</i> (cinco faixas de igual tamanho)"),
    ("fig", "mod_calibracao.png", "Calibração e importância por permutação do modelo escolhido.", 14),

    ("h2", "5.5. KPI justo"),
    ("p", "O modelo de contexto confirma o que a análise exploratória mostrou ({F:mod_kpi}): cada unidade de proporção de ACS derruba o índice em 0,10 "
          "(uma equipe só de ACS teria índice cerca de 10 pontos percentuais abaixo de uma só com profissionais de nível superior), menores de 10 anos "
          "pesam 0,03, e volume e proporção de idosos praticamente não pesam. Das 415 equipes, <b>153 ficam abaixo e 180 acima do esperado com 95% de "
          "confiança</b>, e 82 ficam dentro do esperado (sem evidência de diferença); a Tabela 7 resume."),
    ("fig", "mod_kpi.png", "Efeitos do modelo de contexto (esquerda) e KPI ajustado de cada equipe (direita; vermelho: abaixo do esperado, verde: acima).", 14),
    ("p", "Neste conjunto sintético <b>o ajuste quase não muda o ranking</b>: a correlação de postos entre o índice bruto e o ajustado é 0,999 e apenas 2 das "
          "83 equipes do topo (20%) trocam. O poder preditivo também é o mesmo (AUC 0,966 do KPI ajustado contra 0,966 da média histórica bruta e "
          "0,943 do último mês). A razão está nos dados e não no método: a proporção de ACS é quase igual em todas as equipes (mediana 60%, de 48% a "
          "74%), e cada equipe tem de 86 a 176 atendimentos, de modo que o fator de confiança do encolhimento fica entre 0,98 e 0,99."),
    ("p", "Para verificar que o método faz o que promete quando o contexto varia, construímos uma <b>simulação controlada</b>, que é um teste do método e "
          "não um dado do projeto: 60 equipes com 20% a 90% de ACS e volumes muito desiguais. O índice bruto fica fortemente correlacionado com a proporção de ACS "
          "(r = −0,78), isto é, pune quem tem mais ACS, enquanto o KPI ajustado fica praticamente sem correlação, reordenando 35 das 60 equipes em mais de "
          "dez posições ({F:mod_kpi_simulacao}). Se o KPI fará diferença no Recife depende de o mix real variar tanto assim, o que só o dado do PEC dirá."),
    ("fig", "mod_kpi_simulacao.png", "Simulação controlada: índice bruto e KPI ajustado em função da proporção de ACS da equipe.", 13),
    ("tab", "t_kpi", "Resumo do KPI justo no conjunto sintético"),

    ("h2", "5.6. Rastreamento no MLflow"),
    ("p", "Os resultados estão registrados em cinco experimentos (Tabela 8). O <i>Model Registry</i> guarda <c>equidados-risco-melhor</c> (o escolhido pela "
          "validação cruzada), além dos dois modelos do <i>pipeline</i> do painel do aplicativo. Cada combinação de hiperparâmetros testada é um "
          "<i>run</i> filho com seus parâmetros e métricas, o que permite auditar a busca inteira na interface do MLflow."),
    ("tab", "t_mlflow", "Experimentos registrados no MLflow"),
    ("h2", "5.7. Dashboard"),
    ("p", "No aplicativo, a tela <b>Risco de baixo preenchimento</b> reúne o resultado do modelo para quem planeja a capacitação: o mês previsto, "
          "os indicadores do modelo e o controle negativo; um controle de <b>capacidade de apoio</b> (de 5% a 50% das equipes) que recalcula quantas "
          "ficam em risco alto, com probabilidade mínima e filtros de distrito, unidade e equipe; o gráfico das 15 equipes de maior risco, a "
          "distribuição das probabilidades e a lista exportável; a comparação com as referências simples e a importância das variáveis; e o "
          "<b>KPI justo</b>, com filtros de distrito e situação. A tela apenas lê o último treino gravado: nada é treinado ao abri-la. A conferência "
          "dos números com o MLflow fica numa página própria da área técnica, <b>Rastreio no MLflow</b>, que compara sete métricas e abre os "
          "experimentos e os modelos registrados. O aplicativo lê os atendimentos do banco e, por isso, o KPI justo dele pode diferir em uma ou "
          "outra equipe dos números deste texto, calculados sobre o conjunto versionado em <c>ml/data/</c>."),
    ("p", "A versão de ML sem banco, usada na reprodução por Docker, tem cinco abas. <b>Previsões</b> mostra as equipes a priorizar no mês seguinte, com filtro de distrito, probabilidade mínima e "
          "um controle de capacidade de apoio (de 5% a 50% das equipes) que recalcula na hora quantas ficam em risco alto; traz gráfico das 15 maiores "
          "probabilidades, histograma e tabela exportável. <b>Modelos e métricas</b> compara modelos e baselines por AUC (com intervalo), AUC precisão-revocação, "
          "revocação e precisão, mais a validação cruzada e todas as combinações da busca. <b>KPI justo</b> filtra por distrito e situação, mostra o gráfico de "
          "KPI por volume e os efeitos do contexto. <b>Métricas do Projeto 3</b> traz as taxas de preenchimento de raça/cor, deficiência, orientação sexual "
          "e identidade de gênero por mês e por distrito, com filtros de período e distrito. A aba <b>Sobre</b> resume problema, método, "
          "resultado e limitações."),
    ("h2", "5.8. Reprodutibilidade"),
    ("p", "O comando <c>docker compose up --build</c> constrói e sobe o servidor MLflow (porta 5000), o dashboard (8501) e os notebooks (8888, acessível "
          "apenas da própria máquina). O dashboard e os notebooks usam os dados de <c>ml/data/</c>; o servidor MLflow nasce populado porque a imagem "
          "executa o semeador dos experimentos na construção. O repositório inclui testes automatizados dos módulos de ML (painel, vazamento, "
          "comparação, KPI, dataset, notebooks e dashboard), executados em integração contínua a cada <i>push</i>."),

    ("h1", "6. Discussão e limitações"),
    ("p", "<b>O resultado central é negativo e foi mantido assim.</b> Nenhum modelo superou o baseline de média histórica, e relatar isso é parte do rigor: "
          "um AUC de 0,96 isolado pareceria excelente, mas só tem sentido ao lado da régua simples que atinge o mesmo valor. A explicação mais provável "
          "está no gerador de dados, que dá a cada equipe um nível persistente de preenchimento; nesse mundo, o passado da equipe já resume quase todo o "
          "sinal. Não podemos afirmar que o mesmo ocorra no PEC real."),
    ("p", "<b>Dados sintéticos.</b> Nenhum número deste trabalho é um achado sobre o Recife. O que se valida é o <i>pipeline</i>: painel sem vazamento, "
          "validação temporal, busca, comparação com <i>baselines</i>, intervalos por equipe, rastreamento e dashboard. Todo o <i>pipeline</i> pode ser "
          "reexecutado sobre o dado real, importado pelo administrador, sem mudar o código."),
    ("p", "<b>Poucos meses e poucas dobras.</b> São sete meses de painel e três dobras de validação cruzada, a primeira com um único mês de treino. O desvio "
          "entre dobras é uma medida grosseira, e diferenças de milésimos de AUC não devem ser lidas como ordem de qualidade. O <i>holdout</i> usa dois meses."),
    ("p", "<b>Deriva temporal.</b> A prevalência do alvo cai com o tempo e a calibração se deteriora; em produção seria necessário recalibrar e monitorar."),
    ("p", "<b>KPI justo.</b> O ajuste foi validado em simulação controlada, mas, no conjunto sintético, o contexto é parecido entre equipes e o ajuste muda "
          "pouco. Adotá-lo como KPI oficial deve depender de testar com o dado real. Além disso, escolher quais variáveis são “contexto” é uma decisão "
          "de gestão, não só técnica: descontar o distrito, por exemplo, esconderia diferenças territoriais que a gestão talvez queira enxergar."),
    ("p", "<b>Premissa do tipo de profissional.</b> A proporção de atendimentos de ACS entra no modelo e no KPI justo como contexto, e no "
          "conjunto sintético ela pesa porque o gerador assume que ACS perguntam menos (hipótese H10). Essa premissa não tem fonte empírica; com o "
          "dado real, a importância dessa variável pode cair, sumir ou se inverter."),
    ("p", "<b>Deficiência.</b> A deficiência foi mantida fora do alvo e das variáveis preditoras; usá-la como contexto da equipe, já que a taxa agora varia com a idade, é trabalho futuro."),
    ("p", "<b>Uso responsável.</b> O modelo e o KPI priorizam equipes para apoio e capacitação. Eles não devem avaliar profissionais individuais nem ser "
          "usados para punir; a lição de [Obermeyer et al. 2019] é que a definição do alvo e do proxy decide quem é beneficiado."),

    ("h1", "7. Conclusão e trabalhos futuros"),
    ("p", "Apresentamos o EquiDados, uma solução de aprendizado de máquina para priorizar equipes de Saúde da Família segundo o preenchimento dos campos de "
          "equidade. Com análise exploratória interpretada, validação temporal justificada, seis modelos comparados com Grid e Random Search, "
          "<i>baselines</i> e intervalos de confiança por equipe, rastreamento no MLflow, dashboard offline e ambiente conteinerizado, a solução atende "
          "aos requisitos técnicos e de reprodutibilidade. O achado mais importante é metodológico: em dados com forte persistência, a média histórica da "
          "equipe é um <i>baseline</i> difícil de superar, e relatá-lo evita vender como inteligência o que a gestão já tem."),
    ("p", "Como trabalhos futuros, destacamos: (i) refazer todo o <i>pipeline</i> com o dado real do PEC, quando importado, e verificar se a persistência e o "
          "ajuste de contexto se comportam como no conjunto sintético; (ii) incluir variáveis que o histórico não resume, como rotatividade de "
          "profissionais, capacitações recentes e campanhas; (iii) um segundo modelo, de recomendação de serviços por distrito segundo o perfil da "
          "população atendida, que só faz sentido com dado real, porque no conjunto sintético orientação e gênero não variam por distrito; (iv) monitoramento "
          "e recalibração periódica; (v) estudo de impacto: apoiar as equipes priorizadas melhora o preenchimento?; e (vi) evoluir o Assistente do "
          "aplicativo, hoje baseado em perguntas e respostas fixas por palavras-chave, para consultas menos estáticas."),

    ("h1", "Apêndice A. Atendimento à especificação"),
    ("p", "A Tabela 9 liga cada requisito da especificação do projeto de Machine Learning I ao ponto do trabalho e do repositório "
          "em que ele é atendido."),
    ("tab", "t_espec", "Requisitos da especificação e onde são atendidos"),

    ("h1", "Referências"),
    ("ref", "Bergmeir, C. e Benítez, J. M. (2012) “On the use of cross-validation for time series predictor evaluation”, Information Sciences, v. 191, p. 192–213."),
    ("ref", "Bergstra, J. e Bengio, Y. (2012) “Random search for hyper-parameter optimization”, Journal of Machine Learning Research, v. 13, p. 281–305."),
    ("ref", "Brasil (2009) Ministério da Saúde. Portaria GM/MS nº 992, de 13 de maio de 2009: institui a Política Nacional de Saúde Integral da População Negra. Diário Oficial da União, Brasília, 14 maio 2009."),
    ("ref", "Brasil (2011) Ministério da Saúde. Portaria GM/MS nº 2.836, de 1º de dezembro de 2011: institui a Política Nacional de Saúde Integral de Lésbicas, Gays, Bissexuais, Travestis e Transexuais (Política Nacional de Saúde Integral LGBT). Brasília."),
    ("ref", "Brasil (2018) Lei nº 13.709, de 14 de agosto de 2018: Lei Geral de Proteção de Dados Pessoais (LGPD). Diário Oficial da União, Brasília."),
    ("ref", "Breiman, L. (2001) “Random forests”, Machine Learning, v. 45, n. 1, p. 5–32."),
    ("ref", "Breiman, L., Friedman, J., Olshen, R. e Stone, C. (1984) Classification and Regression Trees. Wadsworth, Belmont."),
    ("ref", "Brier, G. W. (1950) “Verification of forecasts expressed in terms of probability”, Monthly Weather Review, v. 78, n. 1, p. 1–3."),
    ("ref", "Cerqueira, V., Torgo, L. e Mozetič, I. (2020) “Evaluating time series forecasting models: an empirical study on performance estimation methods”, Machine Learning, v. 109, n. 11, p. 1997–2028."),
    ("ref", "Cover, T. e Hart, P. (1967) “Nearest neighbor pattern classification”, IEEE Transactions on Information Theory, v. 13, n. 1, p. 21–27."),
    ("ref", "Efron, B. (1979) “Bootstrap methods: another look at the jackknife”, The Annals of Statistics, v. 7, n. 1, p. 1–26."),
    ("ref", "Efron, B. e Morris, C. (1973) “Stein’s estimation rule and its competitors: an empirical Bayes approach”, Journal of the American Statistical Association, v. 68, n. 341, p. 117–130."),
    ("ref", "Fawcett, T. (2006) “An introduction to ROC analysis”, Pattern Recognition Letters, v. 27, n. 8, p. 861–874."),
    ("ref", "Freund, Y. e Schapire, R. E. (1997) “A decision-theoretic generalization of on-line learning and an application to boosting”, Journal of Computer and System Sciences, v. 55, n. 1, p. 119–139."),
    ("ref", "Friedman, J. H. (2001) “Greedy function approximation: a gradient boosting machine”, The Annals of Statistics, v. 29, n. 5, p. 1189–1232."),
    ("ref", "Hosmer, D. W., Lemeshow, S. e Sturdivant, R. X. (2013) Applied Logistic Regression, 3. ed. Wiley, Hoboken."),
    ("ref", "IBGE (2020) Pesquisa Nacional de Saúde 2019. Instituto Brasileiro de Geografia e Estatística, Rio de Janeiro."),
    ("ref", "IBGE (2022) Censo Demográfico 2022: tabelas do Sistema IBGE de Recuperação Automática (SIDRA) para o município do Recife. Instituto Brasileiro de Geografia e Estatística."),
    ("ref", "Kaufman, S., Rosset, S., Perlich, C. e Stitelman, O. (2012) “Leakage in data mining: formulation, detection, and avoidance”, ACM Transactions on Knowledge Discovery from Data, v. 6, n. 4, art. 15."),
    ("ref", "Merkel, D. (2014) “Docker: lightweight Linux containers for consistent development and deployment”, Linux Journal, n. 239."),
    ("ref", "Obermeyer, Z., Powers, B., Vogeli, C. e Mullainathan, S. (2019) “Dissecting racial bias in an algorithm used to manage the health of populations”, Science, v. 366, n. 6464, p. 447–453."),
    ("ref", "Pedregosa, F. et al. (2011) “Scikit-learn: machine learning in Python”, Journal of Machine Learning Research, v. 12, p. 2825–2830."),
    ("ref", "Saito, T. e Rehmsmeier, M. (2015) “The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets”, PLoS ONE, v. 10, n. 3, e0118432."),
    ("ref", "Souza, I. M., Araújo, E. M. e Silva Filho, A. M. (2024) “Tendência temporal da incompletude do registro da raça/cor nos sistemas de informação em saúde do Brasil, 2009–2018”, Ciência & Saúde Coletiva, v. 29, n. 3, e05092023."),
    ("ref", "Spizzirri, G. et al. (2021) “Proportion of people identified as transgender and non-binary gender in Brazil”, Scientific Reports, v. 11, art. 2240."),
    ("ref", "Wilson, E. B. (1927) “Probable inference, the law of succession, and statistical inference”, Journal of the American Statistical Association, v. 22, n. 158, p. 209–212."),
    ("ref", "Zaharia, M. et al. (2018) “Accelerating the machine learning lifecycle with MLflow”, IEEE Data Engineering Bulletin, v. 41, n. 4, p. 39–45."),
]
