# Guia técnico: cloud

## Onde cada peça roda
| Serviço | Onde | O que é | Definição |
|---|---|---|---|
| `equidados-app` | Render | Painel Streamlit (login Google) | `Dockerfile` |
| `equidados-api` | Render | API FastAPI `/v1` | `Dockerfile.api` |
| `equidados-web` | Render (estático) | Site do cliente; lê **só a API** | `web/` |
| `equidados-mlflow` | Render | MLflow, treinado na construção da imagem | `Dockerfile.mlflow` |
| Banco | Neon | Postgres `equidade_v2` | [banco_de_dados](../banco_de_dados/README.md) |
| CI e rotinas | GitHub Actions | Testes e atualização das fontes | `.github/workflows/` |

Tudo está declarado em `render.yaml`. O app, a API e o ML conversam com o Neon (cada um com o seu login); o site fala só com a API e nunca toca no banco. O MLflow é consultado, não é dependência.

## Endereços
- Painel: https://equidados-app.onrender.com
- Site do cliente: https://equidados-web.onrender.com
- API (documentação): https://equidados-api.onrender.com/docs (a raiz devolve 404, e é normal)
- MLflow: https://equidados-mlflow.onrender.com

**Plano gratuito:** o serviço dorme e leva cerca de 1 minuto para acordar na primeira visita.

## Do commit ao ar
1. Push em uma branch; o CI (`ci.yml`) migra o banco de teste e roda os testes.
2. Merge no `main` só com CI verde.
3. O Render reconstrói os serviços (3 a 5 minutos).

Rotinas agendadas: `atualizar-fontes.yml` (dia 5 de cada mês) e `frescor-semanal.yml` (segundas, confere a idade dos dados).

## Configuração e segredos
Nada disso vai para o repositório. Fica no painel do Render (*Environment*), nos segredos do GitHub e no `.env` local.

| Onde | Variável | Para quê |
|---|---|---|
| Render (app, API) | `NEON_DATABASE_URL_LEITURA` | Login `v2_leitura` |
| Render (app, API) | `NEON_DATABASE_URL_IMPORTADOR` | Login `v2_importador` (só importação) |
| Render (app) | `EQUIDADOS_AMBIENTE=producao` | Liga o login Google |
| Render (app) | `[auth]` do Streamlit e segredo do cookie | OIDC do Google |
| Render (api) | `EQUIDADOS_API_ORIGENS` | Libera o CORS do site (endereço exato, sem barra final) |
| Render (web) | `EQUIDADOS_WEB_API_URL`, `EQUIDADOS_WEB_API_KEY` | Geram o `config.js` no build; use chave **só de leitura** |
| Render (app) | `EQUIDADOS_FONTES`, `EQUIDADOS_FONTE_PADRAO`, `EQUIDADOS_MODULO_ACADEMICO` | Versão demo × final |
| GitHub | `NEON_DATABASE_URL_V2` | Banco da v2 (atualização mensal e alerta semanal) |
| GitHub | `NEON_DATABASE_URL_CI` | Banco de **teste** (CI) |

Mudou uma variável do site? É preciso novo deploy do `equidados-web`, porque o `config.js` é gerado no build.

## API `/v1`
Só `/v1/saude` é aberto. As demais rotas pedem `X-API-Key`, com escopo **leitura** (fontes, território, resumo, distritos, equipes, risco, atualizações) ou **importar** (lotes: criar, publicar, reverter, descartar, sempre em nome de um administrador).
```powershell
python -m src.api.cli criar "Tela do cliente" --por admin@exemplo.com    # a chave aparece uma única vez
uvicorn src.api.app:app --reload                                          # docs em /docs
```
Código: `src/api/` (`app.py`, `consultas.py`, `chaves.py`, `cli.py`). No banco fica só o hash da chave. A API devolve só agregados; contagens abaixo de 10 vêm suprimidas.

## Site do cliente (`web/`)
HTML, CSS e JS puros, sem build. Local: copie `web/config.exemplo.js` para `web/config.js`, rode `python -m http.server 8080` dentro de `web/` e libere `http://localhost:8080` em `EQUIDADOS_API_ORIGENS`. Se abrir sem dados, confira nesta ordem: URL e chave não trocadas, `EQUIDADOS_API_ORIGENS` exata, e a API acordando.

## CI e banco de teste
Os testes criam e removem dados, então **nunca** rodam na produção. O segredo `NEON_DATABASE_URL_CI` deve apontar para uma **branch do Neon** chamada `ci-testes`, criada a partir da `production`, com o role `v2_owner` e **sem expiração**.

Se a branch for apagada ou recriada:
1. Neon: crie a branch `ci-testes` a partir da `production`.
2. **Connect** > role `v2_owner` > **desligue "Connection pooling"** e copie a string. O host **não pode ter `-pooler`** (ex.: `ep-xxxx.sa-east-1.aws.neon.tech`, não `ep-xxxx-pooler.sa-east-1...`).
3. GitHub > Settings > Secrets and variables > Actions > atualize `NEON_DATABASE_URL_CI`.
4. Reexecute o CI.

**Por que sem pool:** os testes usam `SET ROLE` por sessão e, com o pool do Neon (PgBouncer), o papel vaza entre conexões: a migração entra como `v2_owner` mas roda como `v2_leitura`. Para conferir, veja o host da string: com `-pooler`, está errada.

Sintomas: `password authentication failed` (segredo antigo), `permission denied for database` na migração (o `v2_owner` sem privilégio na cópia), `permission denied for table` nos testes (role errado no segredo). A branch de teste desatualizada também faz a validação ter mais testes fora da tolerância.

Os testes de banco rodam um por vez (`concurrency` no `ci.yml`), então um run pode esperar o outro.

## Documentos desta pasta
[PUBLICACAO.md](PUBLICACAO.md): guia completo para publicar (contas, OAuth, o que foi e o que não foi testado).

## Antes de mexer
- Mudou o `render.yaml`, um Dockerfile ou uma variável? Confira o deploy depois do merge.
- Nunca coloque chave ou string de conexão em arquivo versionado, issue, PR ou chat. Vazou? Revogue e crie outra.
- Em produção, `validar_ambiente()` recusa configurações inseguras (modo dev, conta dona).
- Limite do Neon gratuito: 10 branches e 1 GB. Antes de criar uma branch nova, veja se há espaço.
