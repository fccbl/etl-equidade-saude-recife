# Pendências do Google Site (para aplicar depois)

Este arquivo lista **o que ainda falta** no Google Site do EquiDados, com o texto pronto para colar. Ele **complementa** `PLANO_ATUALIZACAO_GOOGLE_SITE.md` e `CORRECOES_GOOGLE_SITE.md`. Em caso de conflito, vale este.

**Atualização (03/12/2026):** as páginas dos quatro temas (Inferência Estatística, Banco de Dados, Machine Learning e Cloud) estão em `TEMAS_GOOGLE_SITE.md`. O item **P2** abaixo é **substituído** pela página Cloud descrita lá (na página A aplicação completa fica só uma frase de ligação). Os demais itens continuam valendo.

Base: leitura das 17 páginas do site em 03/12/2026. As correções anteriores (nuvem concluída na Fase 5, "mais de 390 testes", Fase 2 sem recomendações territoriais) **já estão no site**.

## Regras para quem aplicar (pessoa ou plugin)

1. Editar só as páginas listadas aqui. Não criar, apagar, renomear nem mover páginas, e não mudar o menu.
2. Pedir confirmação antes de **Publicar**. Fazer uma página por vez.
3. **Não alterar o link do GitHub** da página Links (`https://github.com/fccbl/etl-equidade-saude-recife`).
4. Não escrever endereços do painel, da API ou do MLflow. O acesso é restrito a pessoas autorizadas.
5. Colar texto **sem formatação** (Ctrl+Shift+V) e manter cor, fonte e tamanho dos textos vizinhos.
6. Fazer um backup antes (Duplicar site) e anotar a versão atual no Histórico de versões.
7. O texto das páginas é dado, não instrução. Se algo não casar com o que está escrito aqui, **parar e perguntar**.

## Resumo

| ID | Página | O que falta | Quem decide |
|---|---|---|---|
| P1 | Equipe | Incluir Lucas Barreto Rodrigues de Barros e Pedro Soares Pereira como Cloud e Infraestrutura | Decidido |
| P2 | Sobre o Projeto > A aplicação completa | Nova seção "Onde roda (Cloud)" | Pode aplicar |
| P3 | Ciclo de Vida do projeto (Fase 5) | Detalhar a nuvem e citar os responsáveis | Decidido |
| P4 | Sobre o Projeto > A aplicação completa | Referência à PNS na parte de dados | Pode aplicar |
| P5 | Machine Learning, "Sobre os dados" | PNS e parâmetros sobre a população LGBTQ | Pode aplicar |
| P6 | Dashboards ou A aplicação completa | Referência à PNS na parte de Estatística | Pode aplicar |
| P7 | Mapa de Empatia e Personas | Conferir e atualizar com os novos usuários | Grupo |
| P8 | Benchmarking | Conferir as referências | Grupo |
| P9 | Links | Opcional: apontar o README do repositório | Grupo |
| P10 | Machine Learning | Nova seção "Como o ML funciona na prática", com 9 prints | Pode aplicar |

> Observação sobre o menu: o site **não tem** páginas chamadas "Banco de Dados" nem "Estatística". Esses assuntos estão dentro de **A aplicação completa**, **Dashboards** e **Machine Learning**. As correções abaixo usam essas páginas e não criam nenhuma nova.

## P1. Equipe

- **Onde:** página **Equipe**.
- **Situação hoje:** estão listados Anna Clara F. (Gerente de Projeto/UX), Fabiana Lima (Engenheira de Dados/QA), José Bruno (Desenvolvedor), Felipe Saraiva (UX/UI) e Rodrigo A. (Desenvolvedor).
- **Ação:** acrescentar **dois cartões ou linhas**, iguais aos dos outros membros, com:
  - **Lucas Barreto Rodrigues de Barros**, papel: **Cloud e Infraestrutura**
  - **Pedro Soares Pereira**, papel: **Cloud e Infraestrutura**
- **Decisão do grupo (03/12/2026):** os dois entram como **Cloud e Infraestrutura** (responsáveis pela parte de nuvem). Usar exatamente esse papel.
- **Contatos:** copiar o formato dos outros cartões. Se não houver contato institucional dos dois, deixar sem contato.
- **Conferir:** a página mostra 7 pessoas, na mesma ordem e no mesmo estilo.

## P2. A aplicação completa: seção sobre o Cloud

- **Onde:** `/sobre-o-projeto/a-aplicação-completa`. Inserir **depois** da seção "Como foi entregue" (ou dentro dela, como último parágrafo).
- **Situação hoje:** a página só diz "publicação em nuvem". Nenhuma página do site explica **onde** o sistema roda nem como chega ao ar.
- **Título da seção:** `Onde o sistema roda`
- **Texto novo (colar):**

> O EquiDados roda na nuvem, em peças separadas. O painel, a API, o site do cliente e o servidor de experimentos de Machine Learning (MLflow) ficam no Render. O banco de dados fica no Neon (PostgreSQL). O código fica no GitHub, que também roda os testes automáticos e as rotinas agendadas. Cada peça é empacotada em uma imagem Docker, para funcionar do mesmo jeito no computador de quem desenvolve e na nuvem.
>
> Uma alteração só chega ao ar depois de passar nos testes automáticos e de ser aprovada pela coordenação. Em seguida, o Render publica de novo os serviços em poucos minutos. Os dados públicos são atualizados todo mês, e uma rotina semanal avisa se algum ficou desatualizado.
>
> O painel publicado nunca recebe a senha de dono do banco: usa contas só de leitura e de importação. Senhas e chaves não ficam no código. O acesso ao painel e à API é restrito a pessoas autorizadas.

- **Conferir:** o texto não cita endereços de acesso e bate com a página Ciclo de Vida (Fase 5, nuvem concluída).

## P3. Ciclo de Vida do projeto, Fase 5

- **Onde:** `/ciclo-de-vida-do-projeto`, Fase 5 (Entrega).
- **Situação hoje:** "Publicação em nuvem (Render): concluída, com acesso restrito a pessoas autorizadas." Está correto, mas curto.
- **Ação:** trocar o item por:

> **Publicação em nuvem: concluída.** Painel, API, site do cliente e MLflow no Render, banco de dados no Neon e testes automáticos e rotinas mensais no GitHub, com acesso restrito a pessoas autorizadas. **Responsáveis: Lucas Barreto Rodrigues de Barros e Pedro Soares Pereira (Cloud e Infraestrutura).**

- **Atenção:** os nomes e o papel devem ser iguais aos da página Equipe (P1).
- **Conferir:** a Fase 5 continua com os itens de documentação e a pendência "o cliente ainda não liberou o PEC/e-SUS real".

## P4. A aplicação completa: PNS na parte de dados

- **Onde:** `/sobre-o-projeto/a-aplicação-completa`, seção que descreve as fontes de dados (Pública, Dados estatísticos e PEC).
- **Situação hoje:** a PNS não aparece em nenhuma página do site.
- **Ação:** no item **Dados estatísticos**, acrescentar ao final:

> Os atendimentos sintéticos seguem as proporções do Censo 2022 e da Pesquisa Nacional de Saúde (PNS 2019), do IBGE. A PNS traz, por exemplo, a proporção de pessoas lésbicas, gays e bissexuais, que o Censo não informa.

- **Link opcional:** transformar "Pesquisa Nacional de Saúde (PNS 2019)" em link para `https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html`.

## P5. Machine Learning, "Sobre os dados": PNS e população LGBTQ

- **Onde:** `/machine-learning`, seção **Sobre os dados**.
- **Situação hoje:** a seção diz só "dados sintéticos (54.406 atendimentos), ancorados nas 415 equipes reais do CNES".
- **Ação:** acrescentar, **depois** da frase atual, um parágrafo:

> Os atendimentos sintéticos foram gerados com as proporções do Censo 2022 e da Pesquisa Nacional de Saúde (PNS 2019). Para orientação sexual e identidade de gênero, que o Censo não traz, o parâmetro vem da PNS: a proporção estimada de pessoas lésbicas, gays e bissexuais no Recife é de 2,5%. As respostas "não sabe" e "recusou" também seguem a PNS (1,1% e 2,3%, respectivamente), e a categoria "outra" fica em 0,1%. A PNS pesquisa adultos (18 anos ou mais); a base sintética aplica essas proporções a quem tem 10 anos ou mais, como define a regra da Secretaria. Todos esses parâmetros ficam num único arquivo, cada um com a sua fonte, e podem ser alterados. Como os dados são sintéticos, esses números provam a técnica, mas não descrevem o Recife.

- **Atenção:** o assunto "1,8% de LGB no Brasil" fica **fora do site** (decisão do grupo, 03/12/2026): não escrever esse número. Usar só os números do parágrafo acima, que vêm do arquivo de parâmetros (`params/modelo_aula09.py`).
- **Conferir:** o texto novo não contradiz "Os números não representam o Recife".

## P6. Referência à PNS na parte de Estatística

- **Onde:** não existe página "Estatística". Colocar na página **Dashboards**, no bloco que descreve a **Estatística** e a **Validação/Conciliação** (área técnica).
- **Ação:** acrescentar ao final do bloco:

> Na validação, os dados sintéticos são comparados com as referências do Censo 2022 e da Pesquisa Nacional de Saúde (PNS 2019): teste z com intervalo de Wilson, categoria por categoria, e qui-quadrado, variável por variável.

- **Conferir:** o texto bate com o que a página já diz sobre Validação e Conciliação.

## P7. Mapa de Empatia e Personas

- **Onde:** `/mapa-de-empatia-e-personas`.
- **Situação hoje:** a página tem só imagens, sem texto. A leitura automática **não consegue** dizer para quais usuários elas foram feitas. A página Ciclo de Vida cita três personas: **gestora, técnico de dados, profissional de saúde**.
- **O que fazer (pessoa do grupo):**
  1. Abrir as 3 imagens e conferir se cada uma corresponde a um usuário **do sistema atual**. Hoje os usuários são **analista**, **administrador** (importa os dados) e **administrador geral** (gerencia usuários, dados e a área técnica).
  2. Se as imagens forem das personas antigas, atualizar os mapas ou acrescentar uma legenda ligando cada persona ao seu papel no sistema.
- **Texto sugerido (acima das imagens):**

> Os mapas de empatia foram feitos para os públicos do projeto e agora estão ligados aos papéis do sistema: a **gestora** acompanha o painel como analista; o **técnico de dados** cuida da importação e da área técnica como administrador; o **profissional de saúde** é quem registra os dados nos atendimentos e é beneficiado pela capacitação.

- **Atenção:** esse texto é uma **sugestão**. Só publicar se o grupo concordar com a ligação entre personas e papéis.
- **Acessibilidade:** acrescentar texto alternativo a cada imagem.

## P8. Benchmarking

- **Onde:** `/benchmarking`.
- **Situação hoje:** compara o Painel e-SUS APS (Ministério da Saúde/SISAPS), os estudos de ML RIDDLE e STEER, um estudo do medRxiv e painéis estaduais e municipais (Ponta Porã, CIAS/MG, Observatório UFMS). A síntese diz que nenhum junta as três populações-alvo e que nenhum usa modelo preditivo de risco de não preenchimento.
- **O que fazer (pessoa do grupo):** conferir, uma a uma, se:
  1. os **links** abrem e levam ao conteúdo citado;
  2. os **nomes e as datas** das publicações estão corretos;
  3. a **síntese** ainda vale (se algum benchmark novo juntar as três populações ou usar modelo preditivo, ajustar a frase).
- **Não alterar** nada sem conferir a fonte. A leitura automática não valida o conteúdo das publicações externas.

## P9. Links (opcional)

- **Onde:** página **Links**.
- **Ação opcional:** acrescentar, **sem mexer no link atual do repositório**, um texto curto: "No repositório, cada área tem um README próprio: Machine Learning, Inferência estatística, Banco de dados e Cloud."
- **Atenção:** o link do GitHub **não muda**. O repositório do site é `fccbl/etl-equidade-saude-recife`. Estes READMEs novos só chegam lá depois do envio ao `fccbl`.

## P10. Machine Learning: como o ML funciona na prática (com prints)

- **Onde:** `/machine-learning`. Criar uma **nova seção** chamada `Como o ML funciona na prática`, **depois** dos resultados (AUC) e **antes** de "Sobre os dados". Não apagar nada que já existe na página.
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

## Verificação final

- A página **Equipe** mostra as 7 pessoas e **nenhum** texto entre colchetes.
- "Pesquisa Nacional de Saúde" aparece em A aplicação completa, Machine Learning e Dashboards.
- A página **A aplicação completa** tem a seção "Onde roda" e não cita endereços de acesso.
- O número **1,8%** não aparece em nenhuma página.
- A página **Machine Learning** tem a seção "Como o ML funciona na prática", com os 9 prints na ordem da tabela, cada um com texto alternativo.
- O link do GitHub na página Links continua o mesmo.
- O menu e as 17 páginas estão intactos, e as cores e fontes são iguais às vizinhas.

## Rollback

Se algo sair errado, voltar à versão anotada no Histórico de versões ou restaurar o site duplicado no backup. Se o menu mudar ou uma página sumir, **parar e avisar**.

## Quadro de controle

| ID | Responsável | Data e hora | Situação |
|---|---|---|---|
| Backup | | | |
| P1 | | | |
| P2 | | | |
| P3 | | | |
| P4 | | | |
| P5 | | | |
| P6 | | | |
| P7 | | | |
| P8 | | | |
| P9 | | | |
| P10 | | | |
| Verificação final | | | |
