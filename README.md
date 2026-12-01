# EquiDados v2 — Equidade em Saúde (Recife)

| | |
|---|---|
| **Disciplinas** | Machine Learning I e Projeto 3 (e Banco de Dados / Inferência Estatística, que usam o mesmo sistema) |
| **Instituição** | CESAR School |
| **Solução** | **EquiDados**: painel, API e modelos de ML de equidade em saúde na Atenção Primária do Recife |
| **Membros (GitHub)** | Rodrigo Aguiar ([@Rodrigo300511](https://github.com/Rodrigo300511)) · Anna Clara F. · Fabiana Lima · José Bruno · Felipe Saraiva (nomes da [página Equipe](https://sites.google.com/cesar.school/equidados/equipe) do site do projeto) |
| **Site do projeto** | https://sites.google.com/cesar.school/equidados/sobre-o-projeto |

Painel e API de **equidade em saúde** para a Secretaria de Saúde do Recife: mede o preenchimento de raça/cor, deficiência, orientação sexual e identidade de gênero por Equipe de Saúde da Família, para priorizar capacitações. Projeto 3 da CESAR School.
Esta é a **versão 2**, separada da v1: pasta, repositório git e banco próprios. A v1 (`etl-equidade-saude-recife`) permanece como entrega da disciplina e não é alterada por este projeto.

## Por onde começar

| Quero... | Abra |
|---|---|
| Ver a documentação por área (ML, banco, inferência, cloud) | [docs/README.md](docs/README.md) |
| Contribuir com código | [docs/CONTRIBUINDO.md](docs/CONTRIBUINDO.md) |
| Usar os sites (usuário final) | [docs/manual/MANUAL_DO_USUARIO.pdf](docs/manual/MANUAL_DO_USUARIO.pdf) |
| Entender como está construído e conferir os requisitos da Etapa 06 | [docs/projeto/ENTREGA_ETAPA_06.md](docs/projeto/ENTREGA_ETAPA_06.md) |
| Rodar no meu computador | [Como rodar](#como-rodar) e [docs/projeto/VALIDACAO_LOCAL.md](docs/projeto/VALIDACAO_LOCAL.md) |
| Publicar (Render, Neon, login Google) | [docs/cloud/PUBLICACAO.md](docs/cloud/PUBLICACAO.md) |
| Conferir os números com o relatório do professor | [inferencia/PARA_O_PROFESSOR.md](inferencia/PARA_O_PROFESSOR.md) |
| Importar dados reais do PEC | [docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md](docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md) |
| Usar a API de leitura e importação | [API de leitura (/v1)](#api-de-leitura-v1) |
| Ver o plano original e as decisões | [docs/projeto/PLANO_V2.md](docs/projeto/PLANO_V2.md) |
| Ver a análise exploratória (EDA) de ML | [ml/notebooks/01_eda.ipynb](ml/notebooks/01_eda.ipynb) e [Machine Learning: como reproduzir](#machine-learning-como-reproduzir) |

**Pontos de entrada do código:** `streamlit_app.py` (o app), `src/api/app.py` (a API), `src/db/migracoes/` (o banco, em ordem numérica), `src/etl/atualizar_api.py` (atualização dos dados públicos) e `ml/executar.py` (modelo de risco).

## Machine Learning: como reproduzir
Problema: **prever quais equipes de Saúde da Família terão baixo preenchimento (índice composto < 50%) no mês seguinte**, para priorizar apoio. Os dados são **sintéticos** (o dado real do PEC é sigiloso), gerados sobre as 415 equipes reais do CNES. É demonstração da técnica, não achado sobre o Recife.

| Pasta / arquivo | O que tem |
|---|---|
| `ml/notebooks/01_eda.ipynb` | EDA: dicionário, tratamento, estatísticas descritivas e 8 gráficos interpretados (já executado, com saídas) |
| `ml/notebooks/02_modelagem.ipynb` | Validação (holdout e validação cruzada temporais, por que não leave-one-out), KNN, árvore, Random Forest, AdaBoost, regressão logística e gradient boosting com Grid/Random Search, baselines, calibração e o **KPI justo** por equipe |
| `ml/data/` | Dataset de ML: `atendimentos_mock.csv.gz` (uma linha por atendimento) e `painel_equipe_mes.csv` (equipe × mês, features e alvo) |
| `ml/` | Painel equipe × mês, treino e avaliação (`modelo.py`), comparação de modelos (`comparar_modelos.py`), KPI justo (`kpi_justo.py`), rastreio no MLflow |
| `ml/dashboard/dashboard.py` | **Dashboard de ML offline** (sem banco): previsões com capacidade ajustável, modelos e métricas, KPI justo e métricas do Projeto 3, com filtros |
| `streamlit_app.py` (página **Risco**) | Dashboard do aplicativo completo (precisa de banco) |
| `docker-compose.yml` | Sobe MLflow, dashboard de ML e notebooks com um comando |
| `docs/relatorio/` | Relatório no formato SBC (PDF e DOCX) e como regenerar |

```powershell
python -m venv venv; venv\Scripts\activate
pip install -r requirements.txt -r ml/requirements-ml.txt -r ml/requirements-notebooks.txt
python -m ml.exportar_dataset          # regenera ml/data/ (sem banco, usa data/bronze)
jupyter lab notebooks/                      # 01_eda e 02_modelagem, sem banco
python -m ml.comparar_modelos --mlflow  # compara os modelos e grava 3 experimentos no MLflow (~1 min)
python -m ml.kpi_justo                  # KPI justo por equipe
python -m ml.semear_mlflow             # treina e registra no MLflow local (sem banco)
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db   # ver experimentos e Model Registry
```
**Experimentos no MLflow** (`semear_mlflow` grava todos): `equidados-ml-1-validacao-cruzada`, `equidados-ml-2-busca-hiperparametros`, `equidados-ml-3-avaliacao-holdout`, `equidados-ml-4-kpi-justo` e `equidados-risco-baixo-preenchimento` (o pipeline da página Risco). O Model Registry guarda `equidados-risco-melhor` (o escolhido pela validação cruzada), `equidados-risco-logit` e `equidados-risco-hgb`.

**Com Docker (recomendado, sem instalar Python):**
```powershell
docker compose up --build     # MLflow http://localhost:5000 · dashboard http://localhost:8501 · notebooks http://localhost:8888
```
Só o servidor MLflow: `docker build -f Dockerfile.mlflow -t equidados-mlflow . && docker run --rm -p 5000:5000 equidados-mlflow` (servidor MLflow já com o experimento, em http://localhost:5000).

## Ideia central
O dashboard lê de **três fontes selecionáveis**, com o mesmo contrato de dados:

| Fonte | Schema | O que é |
|---|---|---|
| `api` | `api` | Dados públicos (CNES, IBGE, Dados Recife): território e linha de base |
| `mock` | `mock` | Atendimentos **sintéticos** com proporções do Censo/PNS (nunca representam pessoas reais) |
| `pec` | `pec` | Dado real importado pelo administrador (sensível, LGPD) |

## Banco (Neon)
- Database **`equidade_v2`**, papel dono `v2_owner`. Não acessa nenhuma tabela da v1 (`neondb`).
- Schemas: `api`, `mock`, `pec` (contrato idêntico) e `app` (fontes, usuários, lotes de importação).
- O app consulta apenas as views `v_atendimentos`, `v_equipes`, `vw_equidade_distrital` e `vw_completude_por_equipe`.
- Importação: só `admin` (gerente) e `super_admin` (`app.usuario_papel`); o app lê somente **lotes ativos**; formato em [docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md](docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md).
- Regras no banco: `trg_limpar_dados_lgbtqiapn_menor_10` (pessoa), auditoria em `log_auditoria` (sem leitura para os papéis do app), `fn_classificar_completude`, `sp_atualizar_atendimento`, `sp_planejar_capacitacao_com_cursor`.
- "Completude" de orientação/gênero = **taxa de pergunta** (Sim ou Não). "Não" é resposta válida (aula 9).
- Papéis de grupo: `v2_leitura` (SELECT) e `v2_importador` (escrita em lotes).

## Estado do projeto
| Parte | Situação |
|---|---|
| Banco (schemas `api`/`mock`/`pec`/`app`, views comuns, regras da Etapa 04: trigger, funções, procedimentos, auditoria) | feito (migrações 001–018) |
| Dados públicos (CNES, IBGE, Dados Recife) com validação, registro e alerta de defasagem | feito; workflows mensal e semanal |
| Mock sintético e parâmetros estatísticos | feito |
| App Streamlit: visão geral, equidade, equipes, risco, consultas, importação, usuários, validação, conciliação | feito, no ar no Render |
| Consultas avançadas da Etapa 04 (anti join, full outer join, 2 subconsultas) com parâmetros e o SQL à vista | feito (página *Consultas avançadas*) |
| Mapas (por distrito e por unidade), filtros em cascata, download em Excel, exemplo de importação e Assistente de perguntas (sem IA generativa) | feito (migrações 014 e 015 criam `v_unidades_mapa`) |
| Estatística descritiva das equipes (média, mediana, moda, variância, desvio padrão, distribuições, correlações e tendência, com filtros) | feito (Etapa 06) |
| Gestão de dados (CRUD de 4 tabelas, procedimentos, funções, trigger e auditoria, só administrador) | feito (Etapa 06) |
| ML: equipes com risco de baixo preenchimento, com baselines e controle negativo | feito, com rastreio no MLflow |
| Importação do PEC pelo administrador (validação, trava, reversão) | feito, pela tela e pela API |
| API `/v1` de leitura e importação, com chaves | feito, no ar no Render |
| Tela web do cliente (`web/`) | feito, no ar no Render (`https://equidados-web.onrender.com`) |

Os testes rodam no CI a cada push (`pytest`, incluindo os de banco numa branch de teste do Neon).

## Estrutura

```
equidade-saude-recife-v2/
├── streamlit_app.py      entrada do app (menu, login e perfis)
├── src/
│   ├── app/              app Streamlit: paginas/, dados.py (consultas), gestao_dados.py (CRUD), mapas.py, acesso.py (perfis), ui.py
│   ├── api/              API /v1 (FastAPI): app.py, consultas.py, chaves.py, cli.py
│   ├── core/             config.py (fontes), datasource.py (engine por fonte), papeis.py, frescor.py, conciliacao.py
│   ├── db/               migrar.py, usuarios.py e migracoes/ (001 a 018, em ordem)
│   ├── extract/          extratores das APIs públicas (CNES, IBGE, Dados Recife)
│   ├── etl/              atualizar_api.py (extrai, valida, registra e carrega), catalogo.py, carregar_api.py
│   ├── importer/         importação do administrador: contrato, validador, serviço (lotes, trava, reversão)
│   └── mock_service/     gerador de dados sintéticos, cenários, carga no schema mock e API HTTP do mock
├── web/                  tela web do cliente (HTML, CSS e JS puros; lê só a API /v1)
├── tests/                pytest (parâmetros, gerador, banco, importador, API, ML, páginas, atualização, LGPD, acesso)
├── docs/                 documentação por área: ml/, banco-de-dados/, cloud/ (+ projeto/, manual/, relatorio/, apresentacao/); índice em docs/README.md
├── inferencia/           inferência estatística: validacao/ (scripts do professor, cópia fiel), sql/ (consultas do Neon), guias
├── ml/                   Machine Learning: módulos (painel, modelo, executar...), dashboard/, notebooks/, data/, docs/; leia ml/README.md
├── params/               parâmetros estatísticos únicos (aula 9, hipóteses H1–H9)
├── scripts/              checar_antes_do_push.py (verificador de pré-push), gerar_secrets.py
├── data/bronze/          dados brutos extraídos (sem dado pessoal; o workflow mensal guarda os arquivos novos aqui)
├── .github/workflows/    testes (CI), atualização mensal das fontes e alerta semanal de defasagem
├── Dockerfile            imagem do app; Dockerfile.api (API) e Dockerfile.mlflow (servidor MLflow)
├── render.yaml           serviços do Render (app, API, MLflow e tela web)
└── requirements*.txt     dependências: runtime e desenvolvimento (as de ML ficam em ml/)
```

## Nomenclatura
- Código, pastas e tabelas em `snake_case`, em português, sem acento.
- Migrações: `NNN_nome.sql` (global) e `NNN_nome.por_fonte.sql` (aplicada em cada schema de fonte).
- Categorias seguem a ficha do e-SUS (ex.: "Homem transgênero", "Não-Binário", "Travesti").
- Papéis do banco com prefixo `v2_`.

## Como rodar
```bash
python -m venv venv
venv\Scripts\activate                      # Windows
pip install -r requirements.txt
copy .env.example .env                     # preencher NEON_DATABASE_URL da v2
python -m src.db.migrar                    # cria/atualiza schemas e contrato
python -m src.etl.carregar_api            # carrega data/bronze -> schemas api e pec
python -m src.etl.atualizar_api           # extrai de novo (CNES, IBGE, Dados Recife), valida e carrega
python -m src.core.frescor --verificar    # idade dos dados públicos; sai com código 1 se defasado
python -m src.mock_service.carregar_mock --cenario base --seed 2026   # mock -> schema mock
python -m ml.executar --fonte mock     # treina o ML, grava no banco e registra no MLflow (precisa do mock carregado)
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db   # ver experimentos, métricas e o Model Registry (pip install -r ml/requirements-ml.txt)
docker build -f Dockerfile.mlflow -t equidados-mlflow . && docker run --rm -p 5000:5000 equidados-mlflow   # servidor MLflow já populado (sem banco), http://localhost:5000
python -m pytest -q tests                  # os de banco exigem o .env; sem ele são pulados
python scripts/checar_antes_do_push.py     # verificador antes de cada push (PII, segredos, repositório privado, migrações)
uvicorn src.mock_service.api:app --reload  # endpoint do mock em http://127.0.0.1:8000/docs
streamlit run streamlit_app.py             # o app (http://localhost:8501)
```

**Versão demo × versão final.** Variáveis de ambiente (no Render, em *Environment*): `EQUIDADOS_FONTES` (padrão `api,mock,pec`; a versão final usa `api,pec`),
`EQUIDADOS_FONTE_PADRAO` (padrão: `mock` se habilitada, senão `api`) e `EQUIDADOS_MODULO_ACADEMICO` (`0` esconde Validação e Conciliação).
Sem `mock` o seletor, o selo de dado sintético e as páginas dependentes somem. Para **apagar** o mock de vez: remover `src/mock_service/`,
`ml/semear_mlflow.py`, `Dockerfile.mlflow` e `DROP SCHEMA mock CASCADE`. `tests/test_modularidade_mock.py` garante que o app não depende dele.

**Perfis no app.** Em produção o login é OIDC (`st.login`, `[auth]` no `.streamlit/secrets.toml`) e o papel vem de `app.usuario_papel`.
Para testar localmente, defina `EQUIDADOS_MODO_DEV=1`: a barra lateral deixa escolher um e-mail cadastrado (**não é autenticação**).
Três papéis: **analista** (só as 5 telas do painel), **admin** (gerente: painel + importar dados, sem a parte técnica) e **super_admin** (tudo: Modo técnico, Gestão de dados e Usuários).
Cadastrar: `INSERT INTO app.usuario_papel (email, papel) VALUES ('fulano@exemplo.org', 'analista');` (ou `admin`, `super_admin`); o super_admin também cadastra pela página Usuários.

Cenários do mock: `base`, `base_territorial` (raça/cor por distrito, Censo 2022), `anomalia_d03`, `equipe_com_salto`, `baixa_adesao_acs`, `sem_efeito_equipe` (controle negativo do ML) e `completo`.

## API de leitura (/v1)

Concentrador de dados somente leitura, para a tela web do cliente e integrações. Devolve **só agregados** (contagens abaixo de 10 atendimentos vêm com `suprimido: true` e percentuais nulos).

```
python -m src.api.cli criar "Tela do cliente" --por admin@exemplo.com   # mostra a chave uma única vez
uvicorn src.api.app:app --reload                                        # docs em /docs
curl -H "X-API-Key: eqd_..." http://127.0.0.1:8000/v1/resumo
```

Rotas: `/v1/saude` (aberta), `/v1/fontes`, `/v1/territorio`, `/v1/resumo`, `/v1/distritos`, `/v1/equipes?distrito=`, `/v1/risco`, `/v1/atualizacoes`; todas aceitam `?fonte=` (só as habilitadas em `EQUIDADOS_FONTES`). No banco fica apenas o hash da chave (migração 011). **Importação pela API** (chave com escopo `importar`, criada com `--importar-como admin@...`, que age em nome desse administrador; o banco continua conferindo se ele é admin ativo): `POST /v1/lotes` (envia e valida o CSV; 201 validado, 422 rejeitado, 409 duplicado), `POST /v1/lotes/{id}/publicar`, `POST /v1/lotes/{id}/reverter`, `DELETE /v1/lotes/{id}` (descarta lote validado) e `GET /v1/lotes`. Precisa de `NEON_DATABASE_URL_IMPORTADOR` no serviço (migração 013). `EQUIDADOS_API_ORIGENS` libera o CORS da tela web. No Render, o serviço `equidados-api` usa o `Dockerfile.api`.

## Tela web do cliente (web/)

Página estática (HTML, CSS e JS puro, layout do Figma) que lê só da API `/v1`: visão geral, completude por distrito, equipes e risco. Sem build nem dependências. Para rodar local: copie `web/config.exemplo.js` para `web/config.js`, rode `python -m http.server 8080` dentro de `web/` e libere `http://localhost:8080` em `EQUIDADOS_API_ORIGENS` da API.

No Render, o serviço estático `equidados-web` gera o `config.js` no build a partir de `EQUIDADOS_WEB_API_URL` e `EQUIDADOS_WEB_API_KEY` (a chave nunca vai para o repositório). Use uma chave de leitura **só para a tela** (`python -m src.api.cli criar "Tela web" --por ...`), pois qualquer chave num site público pode ser vista no navegador; se vazar, revogue só ela. Depois do deploy, coloque o endereço da tela em `EQUIDADOS_API_ORIGENS` do `equidados-api`.

Se a tela abrir sem dados, confira nesta ordem: (1) `EQUIDADOS_WEB_API_URL` deve ser o endereço da API e `EQUIDADOS_WEB_API_KEY` a chave (os dois campos trocados dão "Invalid URL"); (2) `EQUIDADOS_API_ORIGENS` deve ser **exatamente** o endereço da tela, sem barra no final, sem aspas e sem espaços (senão o navegador bloqueia com "Failed to fetch"); (3) a API gratuita leva cerca de 1 minuto para acordar na primeira visita. Mudou uma variável da tela? É preciso um novo deploy do `equidados-web`, porque o `config.js` é gerado no build.

## Atualização dos dados públicos
- **O que roda:** `python -m src.etl.atualizar_api` executa os extratores dos 8 conjuntos (CNES, IBGE e Censo por bairro, Dados Recife), **valida antes de aceitar** e só então carrega no banco.
  Um arquivo vazio, inválido, com queda de mais de 10% de registros ou, no detalhe do CNES, com menos de 98% do esperado, é **rejeitado**: o arquivo é removido e o anterior continua valendo.
  Conteúdo idêntico ao anterior vira `sem_mudanca` (conta como verificado, sem acumular arquivo repetido).
  A comparação usa o hash do **conteúdo** (JSON canônico, sem ordem de registros), igual no Windows e no GitHub.
- **Registro:** cada conjunto e cada execução ficam em `app.fonte_atualizacao` (`ok`, `sem_mudanca`, `rejeitado`, `falhou`, `ignorado`).
- **Defasagem:** a idade é medida desde a última verificação bem-sucedida. Limites: CNES 45 dias; Censo e Dados Recife 365 dias.
  O app mostra o aviso no topo e a tabela em *Visão geral*. `python -m src.core.frescor --verificar` sai com código 1 se algo passar do limite.
- **Agendamento (GitHub Actions):** `atualizar-fontes.yml` (dia 5 de cada mês), `frescor-semanal.yml` (segundas, só confere a idade) e `ci.yml` (testes).
  Segredos do repositório: `NEON_DATABASE_URL_V2` (banco da v2; precisa de escrita nos schemas `api` e `pec`) e, opcionalmente, `NEON_DATABASE_URL_CI`
  (use uma **branch de teste** do Neon: os testes criam e removem dados de importação).
- **Depois de atualizar o CNES**, o mock continua ancorado nas equipes antigas até ser regerado: `python -m src.mock_service.carregar_mock --cenario base --seed 2026`.
- **Arquivos novos:** quando algum arquivo de `data/bronze` muda, o próprio workflow faz o commit (autor `github-actions[bot]`), então a próxima
  comparação é sempre com o dado mais recente. Também ficam como artefato do job por 30 dias.

## Conciliação com o relatório do professor
A página **Conciliação** compara 40 números do relatório de validação com os obtidos dos órgãos: 24 batem, 2 são diferenças conhecidas,
8 são de método (referência racial por distrito), 4 são parâmetros de publicações e 2 estão em aberto (o 71.401 de deficiência visual e o 1,8% da PNS).
- **População por Distrito Sanitário** vem do Censo 2022 agregado por bairro (IBGE, 94 bairros, `src/extract/ibge_censo_bairros.py`) e do mapeamento
  bairro → distrito do Dados Recife. O SIDRA não tem nível de bairro. Os adultos 18+ por distrito reproduzem o relatório **na unidade**
  (18+ = 20+ mais 40% da faixa 15–19, pois as faixas são de 5 anos).
- Tabelas `populacao_bairro` e view `v_populacao_distrito` (migração 009), nas três fontes.

## Segurança
- Papéis de banco testados: o importador só escreve no `pec`; leitor e importador não leem `log_auditoria`.
- `.env` nunca é versionado e **não deve reutilizar a string da v1**.
- Nenhuma credencial em código ou chat; rotacionar se exposta.
- Dado de fonte `mock` sempre rotulado como SINTÉTICO.
