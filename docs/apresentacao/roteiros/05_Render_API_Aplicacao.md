# Roteiro 05: Render, API e aplicação (≈ 10 min, 10 slides)

Público: professora. Mostra onde cada peça roda, como a API se integra e como o código chega ao ar.

## Slide 1: Capa (0:30)
"Esta é a última apresentação: como a solução vai ao ar e como as ferramentas conversam entre si."

## Slide 2: Serviços no Render (1:30)
"Quatro serviços, definidos em `render.yaml`: `equidados-app`, o painel Streamlit; `equidados-api`, em FastAPI; `equidados-web`, o site estático; e `equidados-mlflow`. Os três primeiros falam com o Neon, cada um com o seu login; o site fala só com a API e nunca toca no banco. O GitHub dispara testes e deploy a cada merge no main."

## Slide 3: A aplicação Streamlit (2:30)
"Imagem Docker com Python 3.13 slim, usuário sem privilégios, health check em `/_stcore/health` e porta vinda da variável PORT. Na partida, um script monta os segredos do Streamlit a partir das variáveis do ambiente. No painel do Render ficam as conexões do Neon (leitura e importador), o login Google e o segredo do cookie. Nada disso vai para o repositório. `EQUIDADOS_AMBIENTE=producao` liga o login Google."

## Slide 4: Login e papéis (3:30)
"O usuário clica em entrar; o Google devolve a identidade verificada com o e-mail (OIDC); o app procura esse e-mail em `app.usuario_papel`, e quem não está na tabela não entra; o papel define o menu. Não há senha própria para guardar. O que a tela esconde, o servidor e o banco conferem de novo, e mudanças de papel vão para o log."

## Slide 5: A API /v1 (4:45)
"FastAPI com chave no cabeçalho `X-API-Key`; só `/v1/saude` é aberto, para o health check. Escopo **leitura**: fontes, território, resumo, distritos, equipes, risco e atualizações. Escopo **importar**: listar e criar lotes, publicar, reverter e descartar, sempre em nome de um administrador identificado. As chaves são criadas por linha de comando. O CORS libera só o endereço do site. É para o cliente consumir os dados sem abrir o painel."

## Slide 6: O site lê só a API (5:45)
"O navegador abre o site estático; o JavaScript chama a API com a chave de leitura; a API confere a chave e consulta as views no Neon. O `config.js` é gerado no build do Render a partir de uma variável de ambiente, então a chave não vai ao git. Páginas: visão geral, completude por distrito, equipes e risco."

## Slide 7: Integração em torno do banco (6:45)
"Os dados entram por ETL e importação; o banco tem os três esquemas com o mesmo contrato de views; o ML grava execução e previsões no esquema `app`; as telas leem. App e API usam o login de leitura, e o de importador só para importar. O MLflow é consultado, não é dependência: se estiver dormindo, a tela avisa e oferece tentar de novo."

## Slide 8: MLflow no Render (7:45)
"A imagem treina na construção, com `ml/data` e as equipes do CNES guardadas no repositório, sem banco e sem segredos. Registra experimentos e Model Registry, serve interface web e API REST somente leitura, e a página Rastreio no MLflow confere 7 métricas por REST e abre o run. Cada deploy refaz tudo, o que é reprodutível. Limite conhecido: carregar o modelo de fora ainda exige proxy de artefatos."

## Slide 9: Do commit ao ar (9:00)
"Push numa branch; GitHub Actions migra o banco de teste e roda mais de 390 testes; merge no main só com CI verde e com a nossa autorização; o Render reconstrói os serviços em 3 a 5 minutos. Rotinas agendadas: atualizar fontes públicas no dia 5 de cada mês e conferir o frescor dos dados toda semana. Cuidado: os testes de banco rodam um por vez, na branch de testes do Neon, então um pode esperar o outro."

## Slide 10: Plano gratuito (10:00)
"No plano gratuito o serviço dorme após alguns minutos e leva cerca de 1 minuto para acordar, e o MLflow também. Para ele, a página Rastreio no MLflow mostra spinner, espera até 75 s, tem o botão 'Tentar de novo' e não guarda falhas em cache. Localmente, `docker compose` sobe o MLflow, o dashboard de ML e os notebooks."

## Perguntas prováveis
- **Por que o site não acessa o banco?** Reduz superfície de ataque: só a API, com chave e escopo, fala com o banco.
- **E se a chave de leitura vazar?** Só lê; revoga-se e cria-se outra por linha de comando.
- **Por que o app lê o Postgres e não o MLflow?** Para não depender de um serviço que dorme.
- **O que acontece num deploy ruim?** O merge só ocorre com CI verde, o que barra a maioria dos erros antes do deploy.
