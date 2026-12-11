# CLAUDE.md: como o EquiDados v2 funciona, em detalhe

Este arquivo é lido por quem (pessoa ou agente) vai alterar o código. Ele explica **como as peças funcionam e por quê**. Para o mapa de pastas e documentos, veja [docs/README.md](docs/README.md); para o fluxo de trabalho, [docs/CONTRIBUINDO.md](docs/CONTRIBUINDO.md). Onde este arquivo e o código divergirem, **o código vence**: corrija este arquivo.

---

## 1. O que é o projeto

Painel, API e modelos de ML de **equidade em saúde** para a Secretaria de Saúde do Recife (Projeto 3, CESAR School). Mede o **preenchimento** de raça/cor, deficiência, orientação sexual e identidade de gênero nos atendimentos da Atenção Primária, **por equipe de Saúde da Família**, para priorizar capacitação.

Princípios que valem para tudo:
- A unidade de análise é a **equipe**. Nunca avaliar pessoas ou profissionais individuais, nunca montar ranking de profissionais.
- "Completude" de orientação e gênero é a **taxa de pergunta** (Sim ou Não). "Não" é resposta válida; campo vazio é "não perguntado".
- Hoje só há **dado sintético** (fonte `mock`, mostrada ao usuário como **"Dados estatísticos"**). O dado real (PEC) é sigiloso e entra por importação do administrador. Nenhum número do mock pode ser apresentado como estatística do Recife.
- LGPD: nada que identifique pessoa no repositório nem na API.

Stack: Python 3.13, Streamlit (painel), FastAPI (API), SQLAlchemy sem ORM + SQL escrito à mão, Postgres no Neon, scikit-learn + MLflow, HTML/CSS/JS puros (site do cliente), Docker, Render, GitHub Actions.

---

## 2. Comandos essenciais

Windows (PowerShell). Ambiente: `python -m venv venv; venv\Scripts\activate; pip install -r requirements-dev.txt`. O `.env` (nunca versionado) precisa de `NEON_DATABASE_URL` apontando para **o seu banco de desenvolvimento**.

```powershell
python -m src.db.migrar                          # aplica migrações que faltam (idempotente)
python -m src.etl.carregar_api                   # data/bronze -> schemas api e pec
python -m src.etl.atualizar_api                  # extrai CNES/IBGE/Dados Recife, valida e carrega
python -m src.mock_service.carregar_mock --cenario base --seed 2026    # gera e carrega o mock
python -m ml.executar --fonte mock           # treina o ML e GRAVA no banco (exige o mock carregado)
python -m src.db.usuarios listar                 # também: adicionar, desativar
python -m src.api.cli criar "Nome" --por admin@x.org                   # chave da API (aparece uma vez)
streamlit run streamlit_app.py                   # painel em http://localhost:8501
uvicorn src.api.app:app --reload                 # API em http://127.0.0.1:8000/docs
python -m pytest -q tests                        # testes (os de banco exigem .env)
python scripts/checar_antes_do_push.py           # PII, segredos, migrações: rode antes de cada push
```

Pontos de entrada: `streamlit_app.py` (painel), `src/api/app.py` (API), `src/db/migracoes/` (banco), `src/etl/atualizar_api.py` (fontes públicas), `ml/executar.py` (ML).

---

## 3. Arquitetura

```
 Fontes públicas ─► src/extract ─► data/bronze ─► src/etl ─► schema api ─┐
 params + mock_service (gerador) ─────────────────────────► schema mock ─┤
 Importação do PEC (admin) ─► src/importer ───────────────► schema pec ──┤
                                                                         ▼
                                   Neon Postgres (equidade_v2) + schema app (usuários, lotes, ML, chaves)
                                                                         │ só VIEWS
                          ┌──────────────────────┬───────────────────────┴───────────┐
                          ▼                      ▼                                   ▼
                  src/app (Streamlit)     src/api (FastAPI /v1)              ml (treino, grava em app.ml_*)
                  streamlit_app.py                │                                  │
                                                  ▼                                  ▼
                                          web/ (site do cliente)               MLflow (Render)
```

### 3.1 Três fontes, um contrato
Os schemas `api`, `mock` e `pec` têm **as mesmas tabelas e views**. A fonte escolhida define o `search_path` da conexão (`SET search_path TO <fonte>, app`, em `src/core/datasource.py`). O código nunca sabe de qual fonte lê. Consequência prática: **toda tela, rota ou consulta nova deve usar só as views do contrato** (`v_atendimentos`, `v_equipes`, `v_pessoa_ficha`, `v_unidades_mapa`, `vw_equidade_distrital`, `vw_completude_por_equipe`).

| Fonte (código) | Schema | No app | Conteúdo |
|---|---|---|---|
| `api` | `api` | Pública | CNES, IBGE, Dados Recife. Território e linha de base, **sem atendimentos** |
| `mock` | `mock` | Dados estatísticos | Atendimentos sintéticos (54.406), ancorados nas 415 equipes reais do CNES |
| `pec` | `pec` | PEC | Dado real importado em lotes. Sensível |

O nome técnico `mock` permanece no código, no banco e nas migrações; só o rótulo exibido mudou (`FONTES` em `src/core/config.py`, e `format_func` do seletor em `streamlit_app.py`).

### 3.2 Conexões e papéis de banco (`src/core/config.py`, `datasource.py`)
Três conexões, com privilégios distintos:

| Variável | Login | Pode | Onde |
|---|---|---|---|
| `NEON_DATABASE_URL` | `v2_owner` (dono) | Migrar, carregar, jobs | Só `.env` local e jobs do GitHub. **Nunca no app publicado** |
| `NEON_DATABASE_URL_LEITURA` | `v2_leitura` | Só `SELECT` | Render (app e API) |
| `NEON_DATABASE_URL_IMPORTADOR` | `v2_importador` | Escreve só o da importação | Render (app e API) |

`obter_engine(fonte, papel)` é cacheado (`lru_cache`). Com login dedicado configurado, conecta direto como o papel; sem ele (**só em desenvolvimento**) usa a conta dona e faz `SET ROLE`. Em produção, `database_url()` **exige** a variável do papel e `validar_ambiente()` **recusa** subir se `NEON_DATABASE_URL` (dono) estiver presente ou se `EQUIDADOS_MODO_DEV=1`.

### 3.3 Papéis de aplicação vs. papéis de banco
Não confundir. **Papéis de banco** (`v2_*`) são logins do Postgres. **Papéis do app** (`analista`, `admin`, `super_admin`) ficam em `app.usuario_papel` (e-mail, papel, ativo) e vêm do login Google. A definição de quem pode o quê está **só** em `src/core/papeis.py` (`PERMISSOES`); o resto do código pergunta `usuario.pode(permissao)`, nunca compara texto. Para criar um papel novo: acrescente em `papeis.py` **e** na migração do `CHECK` de `app.usuario_papel`.

| Papel | Permissões |
|---|---|
| analista | só as 5 telas do painel |
| admin | + `importar_dados` |
| super_admin | + `gerenciar_usuarios`, `gerenciar_dados`, `ver_tecnico` |

**A tela esconde, o servidor e o banco conferem de novo.** Por exemplo, `exigir_admin` em `src/importer/servico.py` reconfere no banco que o e-mail é de um admin ativo, mesmo que a tela já tenha escondido o botão; funções `SECURITY DEFINER` fazem o mesmo para super admin. Não mova uma regra de segurança só para a tela.

### 3.4 Login (`src/app/acesso.py`)
Produção: OIDC do Google via `st.login`. O Dockerfile roda `scripts/gerar_secrets.py`, que monta o `.streamlit/secrets.toml` (bloco `[auth]`) a partir das variáveis `EQUIDADOS_AUTH_*`, porque o Streamlit lê o `[auth]` do arquivo, não do ambiente. Fluxo: Google devolve o e-mail verificado → `_papel_do_email` consulta `app.usuario_papel` (só `ativo`) → sem cadastro, "conta não autorizada". `exigir_login` bloqueia **antes** de qualquer página em produção. **Acesso de demonstração** (migração 020, `src/core/acesso_demo.py`, `src/db/acesso_demo.py`): usuário e senha, sem Google, para quem não consegue usar o login institucional. O formulário só aparece na tela de entrada quando há conta ativa e no prazo. O app envia o PBKDF2 (com sal) da senha e o banco guarda só o SHA-256 dele (migração 021), então o valor guardado não serve para entrar; a conferência, o bloqueio após 5 erros (1 minuto) e a **sessão única** (um login novo encerra o anterior) ficam em funções `SECURITY DEFINER` (`app.fn_demo_*`), e nenhum login do app lê `app.acesso_demo`. O papel vem de `app.usuario_papel` pelo identificador interno `demo-<usuario>@equidados.invalid` (domínio reservado, nunca um e-mail real), então passa pelas mesmas conferências de permissão. **A conta de demonstração tem o acesso completo do papel dela** (decisão do coordenador em 11/12/2026, migração 022, que desfaz a recusa da 021): importa, gerencia dados e cadastra usuários. Riscos aceitos: um usuário cadastrado por ela continua valendo depois que a conta vence, então, ao encerrar a demonstração, revise em `app.log_usuario` o que ela fez (`admin_email` = o identificador interno). Ela **não conta** como super admin na proteção do último (`app.fn_e_conta_demo`), então nunca deixa o sistema sem um super admin real. A sessão é reconferida no banco a cada interação: desativar (`python -m src.db.acesso_demo desativar <usuario> --por <super admin>`) tira o acesso na hora. Validade de 1 a 30 dias; criar e desativar ficam em `log_usuario`. Dev: `EQUIDADOS_MODO_DEV=1` mostra um seletor de e-mail na barra lateral (não é autenticação e é recusado em produção).

### 3.5 O painel (`streamlit_app.py`, `src/app/`)
- `streamlit_app.py` monta o menu e o seletor de fonte. A fonte vai para o `st.session_state["fonte"]` e para a URL (`bind="query-params"`); `ui.fonte_atual()` devolve a fonte efetiva (uma desabilitada cai na padrão).
- **Menu e filtros por fonte (regra: mostrar só o que a fonte consegue gerar):** sem atendimentos (`dados.total_atendimentos(fonte) == 0`, caso da Pública e do PEC sem lote) somem as telas em `PRECISAM_DE_ATENDIMENTOS` (Equidade e qualidade, Equipes). Sem modelo treinado para a fonte (`dados.ml_execucao(fonte) is None`, caso do PEC publicado, já que o ML só roda no `mock`) some também a tela em `PRECISAM_DE_MODELO` (Risco). Sobram Visão geral e Mapas. Ao criar uma tela nova, **acrescente o título dela no conjunto certo**. Dentro das telas, as opções dos filtros saem dos dados da fonte: o mapa por distrito só lista distritos com atendimentos; o mapa de unidades, só unidades com atendimentos (com atendimentos na fonte); em Equidade, o seletor de indicador só oferece os que têm denominador. Como o `st.session_state` guarda a escolha da fonte anterior, **descarte a chave** quando o valor guardado não está nas opções novas (ver `equidade.py`).
- **Filtro de período (datas exatas), por página:** cada tela de atendimentos (Visão geral, Mapas, Equidade, Equipes, Estatística) chama `ini, fim = ui.filtro_periodo(fonte, "<pagina>")` no ponto onde faz sentido; ele mostra um `st.date_input` de intervalo (`key="per_<pagina>"`, também na URL) com os atalhos Tudo, Últimos 90 dias e Últimos 30 dias, limites tirados de `dados.intervalo_datas(fonte)`, e devolve texto ISO ou `(None, None)` quando vale o período inteiro, só uma data foi escolhida ou a fonte não tem atendimentos. **Não há filtro na barra lateral** (a lateral é só de fonte e usuário) **nem na tela Risco** (o modelo usa o histórico completo). As funções de `dados.py` aceitam `ini`/`fim` (bind `:ini`/`:fim`, inclusivo, nunca concatenados) e levam as datas na chave do cache; `equipes()` e `equidade_distrital()` usam as views sem período e recalculam as mesmas colunas direto de `v_atendimentos` com período (`tests/test_filtro_periodo.py` garante que o período inteiro bate com as views). `ui.exigir_periodo(fonte, ini, fim)` para a página se o período não tem atendimentos (o filtro continua visível). Ao criar consulta de atendimentos nova, aceite `ini`/`fim` e use `_periodo()`. Assistente, Consultas, Validação e Gestão de dados (área técnica) ainda usam o histórico completo.
- **Sem comparação por tipo de profissional no painel.** No mock, a diferença entre ACS, enfermeiro e médico é premissa do gerador (H10), sem fonte empírica; por isso Equidade, Equipes e o Assistente não mostram dados por profissional. O campo `profissional_tipo` continua no banco e na importação do PEC (o dado real vai trazê-lo), e o ML e o KPI justo usam a proporção de ACS como contexto, documentada como H10. Não reintroduza a comparação sem dado real.
- **Linguagem neutra:** o painel informa, não julga. Nada de "melhor"/"pior" nos textos da tela (as palavras-chave do Assistente podem ter, para quem digitar assim); o que está abaixo do corte é "precisa de atenção" e o resto, "dentro do esperado". No KPI justo, `ui.SITUACAO_DO_KPI` traduz as três situações gravadas pelo treino para essas duas. `tests/test_linguagem_neutra.py` varre os textos de `src/app`.
- **Visual M2 guardado, fora do ar.** O tema dos produtos web da Mobs2 (lateral escura, topo com abas e linha de filtros, pílulas nas tabelas, tela de entrada nova) ficou em produção de 07/12 a 10/12/2026 e foi retirado a pedido do coordenador. Está na tag `visual-m2` (também nos branches `design-m2` e `manual-prints-m2`), com as regras dele no CLAUDE.md daquela versão e o manual com os prints M2. Para reativar, parta da tag e leve junto o que entrou no `main` depois dela.
- Grupos do menu: **Painel** (5 telas, todos), **Técnico** (só super admin com o toggle "Modo técnico"; inclui **Rastreio no MLflow**, `rastreio_mlflow.py`, que saiu da tela Risco), **Administração** (Importar dados para admin; Gestão de dados e Usuários para super admin).
- Páginas em `src/app/paginas/*.py`; a lógica de consulta em `src/app/dados.py`. Toda função de `dados.py` recebe a **fonte como texto**, que entra na chave do `st.cache_data` (TTL 600 s): trocar de fonte nunca devolve dado de outra. Mantenha isso em funções novas.
- `ui.py` tem o selo da fonte (aviso "Dados SINTÉTICOS" quando `meta["sintetico"]`), `exigir_atendimentos` e componentes comuns.
- **Nomes no mapa (`src/app/mapas.py`):** camada `TextLayer` com o nome do distrito (Distrito 1 a 8) e, no mapa de unidades, o nome do bairro na posição média das unidades dele (não há polígono de bairro na fonte). `_sem_sobreposicao` escolhe quais nomes cabem sem se cobrir, por peso (atendimentos) e pelo zoom inicial; com filtro de distrito o mapa aproxima e cabem mais. `nome_do_bairro` corrige capitalização ("Alto do Mandu") e acentos por uma tabela (`ACENTOS`), porque CNES e Dados Recife vêm sem acento. **Armadilhas do pydeck:** `character_set="auto"` apaga todos os rótulos; sem `character_set` os acentos somem (só ASCII); o conjunto de caracteres tem de ser um texto entre aspas duplas, sem aspas, barra e crase (strings viram expressão JS). Streamlit mantém módulos em memória: reinicie o servidor ao testar mudanças em `mapas.py`.
- Faixas do índice: Baixa (< 50%), Moderada (50% a < 80%), Alta (≥ 80%). Taxas com menos de **30** atendimentos aparecem como "n insuficiente" (cinza).
- A tela **Risco só lê** o último resultado gravado em `app.ml_*` (previsões em `ml_predicao_equipe`, KPI justo por equipe em `ml_kpi_equipe`, migração 019, resumo em `ml_execucao.metricas`). Nada treina ao abrir a página. Os controles de capacidade de apoio, probabilidade mínima e filtros só recalculam a marcação de risco alto e a lista, não o modelo. O dashboard separado `ml/dashboard/` (CSV, sem banco) continua para estudo.
- Variáveis de modo: `EQUIDADOS_FONTES` (padrão `api,mock,pec`; a versão final usa `api,pec`), `EQUIDADOS_FONTE_PADRAO`, `EQUIDADOS_MODULO_ACADEMICO` (`0` esconde Validação e Conciliação). `tests/test_modularidade_mock.py` garante que o app não depende do mock.

### 3.6 Banco (`src/db/`)
- **Migrações** em `src/db/migracoes/` (hoje 001 a 022). `NNN_nome.sql` roda **uma vez no banco**; `NNN_nome.por_fonte.sql` roda **uma vez em cada schema de fonte** com o `search_path` apontado, e `migrar.py` reaplica os `GRANT` de leitura ao final. O controle fica em `app.schema_migracoes (versao, escopo)`. **Nunca edite uma migração já aplicada**; crie a seguinte. 016 e 017 convivem.
- **Regras no banco:** trigger que limpa orientação e gênero de menores de 10 anos; auditoria em `log_auditoria` (sem leitura para os papéis do app); `log_usuario` para mudança de papel; `fn_classificar_completude`; `sp_atualizar_atendimento`; `sp_planejar_capacitacao_com_cursor`. O último super admin ativo não pode ser removido.
- **Cuidado:** não regere o mock de produção sem refazer os ajustes de idade (016/017).

### 3.7 Importação do PEC (`src/importer/`)
Fluxo: **receber → validar → staging → publicar | descartar | reverter**, em `servico.py`.
- Só admin ativo executa qualquer operação (`exigir_admin`).
- O mesmo arquivo (SHA-256) nunca entra duas vezes (`ON CONFLICT (hash_arquivo)`).
- Validação em `validador.py` contra os domínios do banco; erros bloqueiam, avisos não. Cada erro tem linha e coluna. O contrato de colunas está em `contrato.py`; o exemplo para download, em `exemplo.py`.
- Publicar é **uma transação** com trava `pg_try_advisory_xact_lock` (só uma publicação por vez; as demais recebem `ImportacaoEmAndamento`). Última barreira: índice único em `id_externo`.
- O app lê só **lotes ativos** (via `v_atendimentos`). Reverter = desativar o lote; nada é apagado.
- O staging guarda a linha crua só até publicar ou descartar.
- `sincronizar_territorio` copia do `api` para o `pec` o território que falta (idempotente).
- Formato do arquivo: [banco_de_dados/FORMATO_IMPORTACAO_PEC.md](banco_de_dados/FORMATO_IMPORTACAO_PEC.md).

### 3.8 Fontes públicas (`src/extract/`, `src/etl/`)
`atualizar_api.py` extrai 8 conjuntos (CNES, IBGE, Dados Recife), **valida antes de aceitar**: arquivo vazio, JSON inválido, queda de mais de 10% de registros ou, no detalhe do CNES, menos de 98% do esperado → **rejeitado** (o arquivo é removido, o anterior vale). Conteúdo idêntico (hash do JSON canônico) → `sem_mudanca`. Cada execução fica em `app.fonte_atualizacao`. Depois, `carregar_api.py` carrega no banco. `src/core/frescor.py` mede a idade (CNES 45 dias; Censo e Dados Recife 365) e `--verificar` sai com código 1 se defasado. Agendamento no GitHub: dia 5 de cada mês (`atualizar-fontes.yml`) e toda segunda (`frescor-semanal.yml`). O workflow faz commit dos arquivos novos de `data/bronze` (autor `github-actions[bot]`). **Depois de atualizar o CNES, regere o mock**, que fica ancorado nas equipes antigas. O ML sem banco (`ml/exportar_dataset.py`, `ml/semear_mlflow.py`, imagem do MLflow) lê o CNES da data `CNES_DO_MOCK` (em `ml/semear_mlflow.py`, hoje 2026-11-20), não o arquivo mais novo; ao regerar o mock, regere `ml/data` e só então mude essa data (`tests/test_dataset_ml.py` confere).

### 3.9 Dado sintético (`params/`, `src/mock_service/`)
`params/modelo_aula09.py` (versão `aula09-2026.2`) é a **única** fonte de probabilidades e das hipóteses **H1–H10** (H10, o efeito do tipo de profissional, é premissa sem fonte empírica); nada de repetir número em outro lugar. `gerador.py` + `cenarios.py` + `territorial.py` geram a base; `carregar_mock.py` apaga e recarrega o schema `mock` **numa transação** (idempotente). Cenários: `base`, `base_territorial`, `anomalia_d03`, `equipe_com_salto`, `baixa_adesao_acs`, `sem_efeito_equipe` (controle negativo do ML), `completo`. `src/mock_service/validacao.py` compara com a referência (Wilson, teste z, qui-quadrado). `inferencia/validacao/` guarda os scripts do professor (cópia fiel, não altere).

### 3.10 API (`src/api/`)
FastAPI, **só agregados**. Contagens abaixo de 10 vêm com `suprimido: true` e percentuais nulos. Autenticação por `X-API-Key` (formato `eqd_<prefixo>_<segredo>`); no banco fica **só o hash SHA-256**. Escopos: `leitura` (todas as rotas `/v1`, exceto lotes) e `importar` (lotes: criar, publicar, reverter, descartar), sempre **em nome de um administrador identificado** (a chave carrega `usuario_email`, e o serviço reconfere no banco). Só `/v1/saude` é aberto. `?fonte=` aceita só as fontes habilitadas. CORS por `EQUIDADOS_API_ORIGENS` (endereço exato do site, sem barra final). Limite de arquivo de importação: 50 MB. A raiz `/` devolve 404, o que é normal; a documentação está em `/docs`.

### 3.11 Site do cliente (`web/`)
HTML/CSS/JS puros, sem build de framework. Lê **só a API** `/v1`, nunca o banco. O `config.js` é gerado no build do Render por `web/gerar_config.sh` a partir de `EQUIDADOS_WEB_API_URL` e `EQUIDADOS_WEB_API_KEY`, então a chave não vai ao git. Use uma chave de leitura **exclusiva do site** (qualquer chave num site público é visível no navegador; se vazar, revogue só ela). Mudou a variável? É preciso novo deploy.
O menu lateral marca a seção que está na tela (`marcarMenu` em `app.js`: a última seção cujo título chegou a 120 px do topo; no fim da página, a última) e esconde o item Risco junto com a seção quando não há modelo. As barras usam as mesmas faixas do painel (cortes em 50% e 80%); a probabilidade do Risco usa cor neutra, porque ali valor alto não é bom. O texto das tabelas quebra linha, para não haver rolagem lateral no computador. `tests/test_web_navegador.py` abre o site num navegador com a API simulada; precisa do Playwright e é pulado no CI, então rode-o localmente ao mexer em `web/`.

### 3.12 Machine Learning (`ml/`)

Todo o ML mora na pasta `ml/`: módulos Python na raiz dela (pacote `ml`, rode com `python -m ml.executar`), `dashboard/`, `notebooks/`, `data/` (dataset e resultados), `docs/` e os `requirements-ml.txt` e `requirements-notebooks.txt`. Só os Dockerfiles (`Dockerfile.ml`, `Dockerfile.mlflow`) e o `docker-compose.yml` ficam na raiz, junto dos demais; o `.dockerignore` do app exclui `ml/` e `inferencia/`, e o do MLflow (`Dockerfile.mlflow.dockerignore`) exclui só `ml/notebooks`, `ml/docs` e `ml/dashboard`. **Mudou um caminho do ML? Confira os dois Dockerfiles e os `.dockerignore`: o CI roda do código-fonte e não pega arquivo que falta na imagem** (foi o que quebrou os Mapas em produção).

A pasta `inferencia/` reúne o que é de inferência estatística: `validacao/` (scripts do professor, cópia fiel), `sql/` (consultas do Neon; `tests/test_inferencia_sql.py` confere que batem com o app) e os guias. O gerador de dados (`src/mock_service/`) e os parâmetros (`params/`) continuam onde estão, porque o app e o MLflow os importam.Problema: prever equipes com índice composto < 50% no **mês seguinte**. Painel equipe × mês (`painel.py`), modelo e avaliação com **validação temporal** (`modelo.py`), comparação de 6 modelos com busca de hiperparâmetros (`comparar_modelos.py`), KPI justo (`kpi_justo.py`). Escolhido: regressão logística. Resultado honesto: AUC 0,964 contra 0,966 da baseline "média histórica", ou seja, **o modelo praticamente empata com a história da equipe** (correlação 0,87 entre meses). Controle negativo (cenário sem efeito de equipe): AUC 0,51. A tela Risco avisa isso; não esconda essa limitação.
- `executar.py` treina, **grava no banco** (`app.ml_execucao`, `app.ml_predicao_equipe`, migração 007) e registra no MLflow. **O treino não é agendado**: é manual (`python -m ml.executar --fonte mock`).
- `semear_mlflow.py` treina e registra **sem banco** (usado na imagem do MLflow). Seus dados vêm de `ml/data/` e `data/bronze/cnes`, que ficam versionados por isso.
- MLflow: 5 experimentos (`equidados-ml-1-validacao-cruzada`, `-2-busca-hiperparametros`, `-3-avaliacao-holdout`, `-4-kpi-justo`, `equidados-risco-baixo-preenchimento`) e 3 modelos registrados (`equidados-risco-melhor`, `-logit`, `-hgb`).
- O app lê o Postgres, **não depende do MLflow** (ele dorme no plano gratuito). A página técnica **Rastreio no MLflow** confere 7 métricas por REST, espera até 75 s e oferece "Tentar de novo".
- **Não há IA generativa nem servidor MCP** no projeto. O Assistente do painel é por palavras-chave, com perguntas e respostas fixas sobre os dados agregados (**débito técnico**: precisa evoluir para perguntas menos estáticas). Se alguém disser o contrário, confira o código.

---

## 4. Nuvem e entrega

| Serviço | Definição | Observação |
|---|---|---|
| `equidados-app` | `Dockerfile`, health `/_stcore/health` | Streamlit, usuário sem privilégios (uid 10001), porta da variável `PORT` |
| `equidados-api` | `Dockerfile.api`, health `/v1/saude` | FastAPI |
| `equidados-web` | estático, `buildCommand: sh web/gerar_config.sh` | gera o `config.js` |
| `equidados-mlflow` | `Dockerfile.mlflow`, health `/health` | **treina na construção da imagem**; `--workers 1` (512 MB do plano gratuito); cada deploy refaz tudo |

Tudo declarado em `render.yaml`; valores `sync: false` são digitados no painel do Render. Plano gratuito: o serviço **dorme** e leva cerca de 1 minuto para acordar.

**Do commit ao ar:** push → CI (`ci.yml`: migra o banco de teste, depois `pytest`) → merge no `main` só com CI verde → Render reconstrói em 3 a 5 minutos.

### Banco de teste do CI (o ponto mais frágil)
O CI usa o segredo `NEON_DATABASE_URL_CI`, que **deve apontar para uma branch do Neon chamada `ci-testes`**, criada a partir da `production`, com o role `v2_owner` e **sem expiração**. Os testes criam e removem dados, então **nunca** apontam para a produção. Os testes de banco rodam **um por vez** (`concurrency: testes-banco` no `ci.yml`).
Sintomas e causas:
- `password authentication failed for user 'v2_owner'`: a branch foi apagada ou o segredo está velho.
- `permission denied for database` em `CREATE SCHEMA` (passo "Migrar o banco de teste"): o segredo usa a **conexão com pool** (host com `-pooler`). Os testes fazem `SET ROLE` por sessão e o PgBouncer deixa o papel vazar, então a migração roda como `v2_leitura` mesmo logando como `v2_owner`. Use a string **direta** (Connect > desligar "Connection pooling"). Resolvido assim em 01/12/2026 (345 testes passando).
- `permission denied for table ...` nos testes: o segredo usa o role errado (precisa ser o dono).
- Validação com testes fora da tolerância: a branch de teste está desatualizada em relação à produção. O reparo que funcionou foi apagar e recriar a branch a partir da `production`.
Neon gratuito: **10 branches e 1 GB**. Apagar uma branch não afeta a produção.

---

## 5. Convenções

- Código, pastas e tabelas em `snake_case`, português, **sem acento**. Papéis de banco com prefixo `v2_`. Textos da interface com acento.
- Comentários explicam o **porquê**. Docstring de módulo diz o contrato e as garantias.
- SQL à mão; o SQLAlchemy só executa o texto. Parâmetros sempre por bind (`:nome`), nunca por f-string com valor do usuário. Nome de fonte só entra no SQL depois de validado contra `FONTES` (ver `obter_engine`).
- Toda regra nova de dado entra **com teste**. Testes de banco ficam em `tests/` e são pulados sem `NEON_DATABASE_URL`.
- Taxas pequenas: marcar (n < 30 na tela, < 10 na API), nunca esconder em silêncio e nunca concluir a partir delas.

## 6. Armadilhas conhecidas

- **Windows:** arquivos com CRLF (o git avisa "LF will be replaced by CRLF"; é esperado). Saída de scripts com acento pede `PYTHONIOENCODING=utf-8`. `grep -r` na raiz percorre o `venv` e trava: restrinja o caminho.
- **PowerPoint** mantém o `.pptx` aberto travado e cria `~$nome.pptx`; isso bloqueia `git checkout/pull`. Feche o PowerPoint antes de sincronizar. Não versione o arquivo `~$`.
- **Plano gratuito do Render:** a primeira requisição pode levar ~1 minuto. Não é erro.
- **Renomear só o rótulo** de uma fonte (como "Simulação" → "Dados estatísticos") não exige migração; o nome técnico não muda. O painel mostra o rótulo de `FONTES` em `config.py`, e a API devolve o de `app.fonte_metadados`; a migração 018 alinhou os dois (a 001 guarda o texto antigo e não deve ser editada). Para mudar o rótulo de novo, crie outra migração com `UPDATE app.fonte_metadados`.
- **Segredos:** nunca em arquivo versionado, issue, PR ou chat. Vazou? Revogue e crie outro.

## 7. Apresentações, manual e relatório

- **Decks** (`docs/apresentacao/slides/*.pptx`), **roteiros** de fala (`roteiros/*.md` e `.pdf`) e o **gerador** em Python: `python -m docs.apresentacao.gerador.gerar_0X_...` e `gerar_roteiros_pdf`. Os números nos decks vêm de `ml/data/resultados`, do relatório e de `docs/projeto/VALIDACAO_LOCAL.md`; se os dados forem regerados, atualize decks e roteiros. Requer `python-pptx` e `reportlab` (`requirements-relatorio.txt`).
- **Manual do usuário final:** `docs/manual/MANUAL_DO_USUARIO.md` e `.pdf` (`python -m docs.manual.gerar_manual_pdf`). Se mudar nome de botão, menu ou fluxo, atualize o manual.
- **Relatório SBC:** `docs/relatorio/` (PDF e DOCX), gerado por `scripts/relatorio_sbc/`.

## 8. Processo com o repositório

- Branch a partir do `main`; PR para o `main`; **merge só com CI verde e autorização explícita de quem coordena**. Não faça merge por conta própria.
- Não force push, não reescreva histórico do `main`, não use `--no-verify`.
- Antes de cada push: `python scripts/checar_antes_do_push.py`.
- Mudanças que tocam banco de produção (migração, usuário, dado) são feitas pelo dono do banco, com a conexão dona, e **registradas** (log de usuário/auditoria). Não rode contra a produção testes que escrevem.
