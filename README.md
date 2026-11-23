# EquiDados v2 — Equidade em Saúde (Recife)

Versão 2 do pipeline, **separada da v1**: pasta, repositório git e banco próprios. A v1 (`etl-equidade-saude-recife`) permanece como entrega da disciplina e não é alterada por este projeto.

- **Entrega da Etapa 06 (como está feito, requisitos e como conferir)**: [docs/ENTREGA_ETAPA_06.md](docs/ENTREGA_ETAPA_06.md)
- Plano completo: [docs/PLANO_V2.md](docs/PLANO_V2.md)
- Conferência dos números com o relatório (para o professor): [docs/PARA_O_PROFESSOR.md](docs/PARA_O_PROFESSOR.md)
- **Publicação**: [docs/PUBLICACAO.md](docs/PUBLICACAO.md)
- **Como validar localmente**: [docs/VALIDACAO_LOCAL.md](docs/VALIDACAO_LOCAL.md)
- Formato do arquivo de importação do PEC: [docs/FORMATO_IMPORTACAO_PEC.md](docs/FORMATO_IMPORTACAO_PEC.md)
- README e decisões da v1 (referência): [docs/LEGADO_V1.md](docs/LEGADO_V1.md)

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
- Importação: só administradores (`app.usuario_papel`); o app lê somente **lotes ativos**; formato em [docs/FORMATO_IMPORTACAO_PEC.md](docs/FORMATO_IMPORTACAO_PEC.md).
- Regras no banco: `trg_limpar_dados_lgbtqiapn_menor_10` (pessoa), auditoria em `log_auditoria` (sem leitura para os papéis do app), `fn_classificar_completude`, `sp_atualizar_atendimento`, `sp_planejar_capacitacao_com_cursor`.
- "Completude" de orientação/gênero = **taxa de pergunta** (Sim ou Não). "Não" é resposta válida (aula 9).
- Papéis de grupo: `v2_leitura` (SELECT) e `v2_importador` (escrita em lotes).

## Status das fases do plano
| Fase | Situação |
|---|---|
| 0–1 Fundação e contrato | feito (schemas `api`/`mock`/`pec`/`app`, views comuns) |
| 2 Parâmetros, mock, API do mock | feito |
| 3 Regras da Etapa 04 no banco | feito (auditoria, trigger de idade, funções, visões, procedimentos) |
| 4 Extração agendada | **feito**: runner com validação, registro em `app.fonte_atualizacao`, alerta de defasagem e workflows (mensal + semanal) |
| 5 App Streamlit sobre as views | **feito**: seletor de fonte, selo de sintético, taxas com IC e n mínimo, mapa por distrito, equipes, importação (administrador) |
| 6 ML | **feito**: classificador de equipes com risco de baixo preenchimento, com baselines, avaliação temporal e controle negativo |
| 7 Importação e perfis | **feito**: tela de importação (só administrador), validação, publicação com trava, reversão, permissões e login OIDC com portão |
| 8 Validação/metodologia para o professor | **feito**: página Validação, rastreabilidade, scripts originais em `validacao/` |
| 9 Publicação | **pronto para publicar** (login OIDC com portão, logins de banco por papel, tema do site, Dockerfile, guia); o deploy em si depende de contas do grupo |

**Verificado em 21/11/2026:** 175 testes passando; as 8 páginas do app conferidas contra os números esperados (525 unidades, 830 equipes,
415 ESF, 8 distritos; faixas 32/203/180; ML 83 de 415 equipes em risco; validação 26 testes sem rejeição; conciliação 24/2/2/8/4);
workflow de atualização e CI com testes de banco (branch `ci-testes` do Neon) rodando de ponta a ponta no GitHub. **Ainda não verificado:** login real com Google e deploy
(dependem de contas e instalações do grupo; ver [docs/PUBLICACAO.md](docs/PUBLICACAO.md) §8).

## Estrutura

```
equidade-saude-recife-v2/
├── docs/                 plano, publicação, validação local, formato de importação, conciliação para o professor, legado da v1
├── params/               parâmetros estatísticos únicos (aula 9, hipóteses H1–H9)
├── src/
│   ├── core/             config.py (fontes), datasource.py (engine por fonte)
│   ├── db/               migrar.py + migracoes/ (001 fundação, 002 contrato, 003 regras da Etapa 04, 004–006 importação, 007 ML, 008 atualização das fontes, 009 população territorial), usuarios.py
│   ├── extract/          extratores das APIs públicas (CNES, IBGE, Dados Recife)
│   ├── etl/              atualizar_api.py (extrai + valida + registra + carrega), catalogo.py, carregar_api.py; demais = legado v1
│   ├── mock_service/     gerador, cenários, validação, carga no schema mock e API HTTP (gerador_legado.py = v1)
│   ├── importer/         importação do administrador: contrato, validador, serviço (lotes, trava, reversão) 
│   ├── ml/               painel equipe×mês, modelo (logística + baselines), execução e gravação, rastreio no MLflow (rastreio.py)
│   ├── app/              app Streamlit: paginas/, dados.py (consultas), estatistica.py, mapas.py, acesso.py (perfis), ui.py (dashboard_legado.py = v1)
│   └── utils/            testes de conexão e utilitários
├── validacao/            scripts 01–04 do professor (cópia fiel) e LEIA-ME_original.md
├── scripts/              checar_antes_do_push.py (verificador de pré-push), limpar_historico.sh
├── tests/                pytest: parâmetros, gerador, API do mock, banco, importador, ML, páginas, atualização, LGPD, conciliação, acesso
├── data/bronze/          dados brutos extraídos (sem dado pessoal; o workflow mensal guarda os arquivos novos aqui)
├── Dockerfile            imagem de produção (usuário sem privilégios, HEALTHCHECK)
└── .github/workflows/    testes (CI), atualização mensal das fontes e alerta semanal de defasagem
```

Os arquivos `*_legado` (`gerador_legado.py`, `dashboard_legado.py`) e os demais de `src/etl` vêm da v1.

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
python -m src.ml.executar --fonte mock     # treina o ML, grava no banco e registra no MLflow (precisa do mock carregado)
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db   # ver experimentos, métricas e o Model Registry (pip install -r requirements-ml.txt)
docker build -f Dockerfile.mlflow -t equidados-mlflow . && docker run --rm -p 5000:5000 equidados-mlflow   # servidor MLflow já populado (sem banco), http://localhost:5000
python -m pytest -q tests                  # 175 testes (os de banco exigem o .env; sem ele são pulados)
python scripts/checar_antes_do_push.py     # verificador antes de cada push (PII, segredos, repositório privado, migrações)
uvicorn src.mock_service.api:app --reload  # endpoint do mock em http://127.0.0.1:8000/docs
streamlit run streamlit_app.py             # o app (http://localhost:8501)
```

**Versão demo × versão final.** Variáveis de ambiente (no Render, em *Environment*): `EQUIDADOS_FONTES` (padrão `api,mock,pec`; a versão final usa `api,pec`),
`EQUIDADOS_FONTE_PADRAO` (padrão: `mock` se habilitada, senão `api`) e `EQUIDADOS_MODULO_ACADEMICO` (`0` esconde Validação e Conciliação).
Sem `mock` o seletor, o selo de dado sintético e as páginas dependentes somem. Para **apagar** o mock de vez: remover `src/mock_service/`,
`src/ml/semear_mlflow.py`, `Dockerfile.mlflow` e `DROP SCHEMA mock CASCADE`. `tests/test_modularidade_mock.py` garante que o app não depende dele.

**Perfis no app.** Em produção o login é OIDC (`st.login`, `[auth]` no `.streamlit/secrets.toml`) e o papel vem de `app.usuario_papel`.
Para testar localmente, defina `EQUIDADOS_MODO_DEV=1`: a barra lateral deixa escolher um e-mail cadastrado (**não é autenticação**).
Cadastrar um administrador: `INSERT INTO app.usuario_papel (email, papel) VALUES ('fulano@exemplo.org', 'admin');`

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
