# Publicação do EquiDados v2

Guia para colocar o app no ar. O código está pronto para isso; **a publicação em si precisa de contas que só o grupo tem**
(hospedagem, credenciais OAuth). O que foi e o que não foi testado está na última seção.

## 1. Como o acesso é separado

| Quem | Conexão | Pode |
|---|---|---|
| **Jobs e migrações** (CI, você no terminal) | `NEON_DATABASE_URL` (dono `v2_owner`) | tudo no banco `equidade_v2` |
| **App, páginas de leitura** | `NEON_DATABASE_URL_LEITURA` (`v2_app_leitura`) | só `SELECT` nas views e tabelas de referência |
| **App, página de importação** | `NEON_DATABASE_URL_IMPORTADOR` (`v2_app_importador`) | gravar lotes e registros **só no schema `pec`** |

Em produção (`EQUIDADOS_AMBIENTE=producao`) o app **se recusa a iniciar** se receber a conexão do dono ou o modo de desenvolvimento.
Os logins dedicados foram testados: nenhum consegue apagar dados, ler `log_auditoria`, criar objetos, se promover a gerente
(`INSERT` em `app.usuario_papel` é negado) nem enxergar dados da v1.

## 2. Antes de publicar
1. Banco migrado: `python -m src.db.migrar`.
2. Dados carregados: `python -m src.etl.carregar_api`, `python -m src.mock_service.carregar_mock`, `python -m src.ml.executar --fonte mock`.
3. Logins de banco criados (uma vez, com a conta administradora do projeto Neon):
   ```sql
   CREATE ROLE v2_app_leitura    LOGIN PASSWORD '...' CONNECTION LIMIT 25 IN ROLE v2_leitura;
   CREATE ROLE v2_app_importador LOGIN PASSWORD '...' CONNECTION LIMIT 25 IN ROLE v2_importador;
   GRANT CONNECT ON DATABASE equidade_v2 TO v2_app_leitura, v2_app_importador;
   ```
4. Usuários autorizados (só quem estiver nesta tabela entra):
   ```sql
   INSERT INTO app.usuario_papel (email, papel) VALUES
     ('gerente@instituicao.org', 'gerente'), ('analista@instituicao.org', 'analista');
   ```
5. Senhas **novas** (as de desenvolvimento circularam em conversas): `ALTER ROLE v2_app_leitura PASSWORD '...';` e o mesmo para o importador e o dono.

## 3. Login (OIDC)
O app usa `st.login` (OpenID Connect). Com o Google:
1. console.cloud.google.com → APIs e serviços → Credenciais → *ID do cliente OAuth* (aplicativo da Web).
2. *URI de redirecionamento autorizado*: `https://SEU-APP/oauth2callback`.
3. Preencha `[auth]` em `secrets.toml` (modelo em `.streamlit/secrets.toml.example`) com `client_id`, `client_secret` e um `cookie_secret` longo e aleatório.

Quem entra com um e-mail que **não** está em `app.usuario_papel` vê "Acesso não autorizado".

## 4. Opção A: Streamlit Community Cloud
1. Repositório no GitHub (já existe: `Rodrigo300511/Equidados-v2`, **privado**; o Streamlit Cloud precisa de acesso a ele).
2. share.streamlit.io → *New app* → repositório, branch `main`, arquivo `streamlit_app.py`, Python 3.13.
3. *Settings → Secrets*: cole o conteúdo de `.streamlit/secrets.toml.example` já preenchido.
4. *Sharing*: deixe o app **privado** e liste os e-mails permitidos (camada extra além do `app.usuario_papel`).

## 5. Opção B: contêiner (Cloud Run, Render, Fly…)
```bash
docker build -t equidados .
docker run --rm -p 8501:8501 --env-file producao.env equidados
```
`producao.env` com `NEON_DATABASE_URL_LEITURA`, `NEON_DATABASE_URL_IMPORTADOR` e, para o login, as chaves `[auth]`
equivalentes em `STREAMLIT_AUTH_*` ou um `secrets.toml` montado em `/app/.streamlit/`. A imagem roda como usuário sem privilégios,
tem `HEALTHCHECK` e respeita a variável `PORT`.

## 6. Agente (Ollama)
O agente roda num modelo local (Ollama) e **não funciona numa hospedagem comum**. Em produção a página *Perguntar* fica **oculta**,
a não ser que `OLLAMA_HOST` aponte para um servidor Ollama acessível. Em desenvolvimento ela aparece sempre.

## 7. Identidade visual
`.streamlit/config.toml` usa os valores lidos do CSS publicado do Google Site: roxo-índigo `#240066`, texto `#212121`, bege `#857251`,
creme `#FFFAF1`, fontes Viga (títulos) e Open Sans (corpo). **São valores inferidos, não um guia de marca.** Se houver um guia no Figma,
troque só esses valores: nada no código depende deles.

## 8. Rotinas depois de publicar
- Atualização do CNES e alerta de defasagem: `.github/workflows/` (secret `NEON_DATABASE_URL_V2` = conta dona, usada só pelos jobs).
  A atualização roda todo dia 5 e, quando algum arquivo de `data/bronze` muda, **o próprio workflow faz o commit** (autor
  `github-actions[bot]`). O hash que decide "mudou ou não" é do conteúdo (JSON canônico, sem ordem de registros), então é igual
  no Windows e no GitHub. Ao colar o segredo na interface do GitHub não deixe espaço ou quebra de linha no fim do valor.
- Depois de uma atualização do CNES, regerar o mock e retreinar o ML (ver README).
- Rotação de senhas de banco a cada troca de pessoas com acesso.

## 9. O que foi e o que não foi verificado
**Verificado (testes automatizados e execução):** separação dos três logins e seus limites; recusa de produção com conta dona ou modo dev;
tela de entrada sem nenhuma página antes do login; fluxo de importação completo e a corrida entre dois lotes **conectando com o login do
importador**; leitura pelo login do leitor.

**Verificado também, rodando de verdade (21/11/2026):** o segredo `NEON_DATABASE_URL_V2` no GitHub e o workflow "Atualizar fontes públicas"
completo (extração, validação, carga no banco, commit automático de `data/bronze`, verificação de defasagem).

**Verificado também, rodando de verdade (20/11/2026):**
- o `docker build` (imagem de ~1,2 GB) e a execução do contêiner em modo produção com só os dois logins limitados: roda como usuário
  sem privilégios (uid 10001), o `HEALTHCHECK` fica *healthy* e, sem login, só a tela "Acesso restrito" aparece (sem páginas);
- o app num navegador (Chromium), página por página: tema, fontes, mapa por distrito, tabelas e gráficos. Os 12 erros 404 do console
  são o comportamento normal do Streamlit ao abrir um endereço de página direto (ele sonda `/<página>/_stcore/health`), não do app.

**Não verificado (depende de contas ou instalações do grupo):**
- o deploy em si e o `st.login` com um provedor real (sem credenciais OAuth);
- o agente com o Ollama (não está instalado);
- o `NEON_DATABASE_URL_CI` (opcional; sem ele os testes de banco são pulados no GitHub);
- desempenho com vários usuários simultâneos.
