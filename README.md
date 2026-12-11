# EquiDados: equidade em saúde no Recife

| | |
|---|---|
| **Instituição** | CESAR School (Projeto 3, com Machine Learning, Banco de Dados e Inferência Estatística) |
| **Cliente** | Secretaria de Saúde do Recife |
| **Aplicação (painel)** | https://equidados-app.onrender.com ([como acessar](#a-aplicação-no-ar-e-como-acessar)) |
| **Site do projeto** | https://sites.google.com/cesar.school/equidados/sobre-o-projeto |
| **Repositório** | https://github.com/fccbl/etl-equidade-saude-recife |

## Equipe

| Nome | GitHub | Papel |
|---|---|---|
| Anna Clara F. | [@acfa2-bit](https://github.com/acfa2-bit) | Gerente de Projeto e UX |
| Fabiana Lima | [@fccbl](https://github.com/fccbl) | Engenheira de Dados e QA |
| José Bruno Cavalcante Vasconcelos | [@jbcvasconcelos](https://github.com/jbcvasconcelos) | Desenvolvedor |
| Felipe Saraiva | [@felipesaraivab](https://github.com/felipesaraivab) | UX/UI |
| Rodrigo Aguiar | [@Rodrigo300511](https://github.com/Rodrigo300511) | Desenvolvedor |
| Lucas Barreto Rodrigues de Barros | (sem commits; atuou no Render e no login Google) | Cloud e Infraestrutura |
| Pedro Soares Pereira | (sem commits; atuou no Render e no login Google) | Cloud e Infraestrutura |

## A ideia

Para cuidar bem de todas as pessoas, a saúde pública precisa saber quem ela atende. Isso inclui a raça ou cor, se a pessoa tem alguma deficiência, a orientação sexual e a identidade de gênero. Quando esses dados não são perguntados nem registrados no atendimento, grupos inteiros ficam invisíveis, e fica impossível medir se existe desigualdade e combatê-la.

O EquiDados mostra, com clareza, **onde esse registro está acontecendo e onde está faltando**. Ele olha para as 415 equipes de Saúde da Família do Recife, as equipes que atendem nos postos de bairro, e mostra o quanto cada uma está preenchendo essas informações. Com isso, a Secretaria sabe por onde começar a capacitar e não precisa treinar todo mundo ao mesmo tempo.

Um cuidado que vale para tudo: **o foco é sempre a equipe**. O sistema nunca avalia uma pessoa, nunca faz ranking de profissionais e nunca mostra dados que identifiquem alguém.

## O que o projeto entrega

- **Um painel de acompanhamento.** Mostra o preenchimento por distrito, por unidade de saúde e por equipe, com mapas, gráficos e um filtro de datas. Quem acompanha vê rapidamente onde a situação é boa e onde é preocupante.
- **Um aviso antecipado de risco.** Um modelo de aprendizado de máquina aponta quais equipes têm mais chance de preencher pouco no mês seguinte. Assim a capacitação pode chegar antes do problema.
- **Uma conferência dos números.** Testes estatísticos mostram se os dados do sistema se parecem com o Recife de verdade e quanto cada número pode ser levado a sério.
- **Um lugar seguro para os dados reais.** Quando a Secretaria liberar os dados do prontuário, o administrador os importa por um caminho com validações, e qualquer importação pode ser desfeita.
- **Um site e uma API para o cliente.** O site mostra um resumo para quem não usa o painel completo, e a API entrega os mesmos números para outros sistemas, sempre agregados, sem informação pessoal.

## A aplicação no ar e como acessar

| O quê | Endereço | Quem acessa |
|---|---|---|
| **Painel** (a aplicação completa) | https://equidados-app.onrender.com | Pessoas autorizadas, com a conta Google do e-mail cadastrado |
| **Site do cliente** | https://equidados-web.onrender.com | Qualquer pessoa, sem login (só leitura, números agregados) |
| **API** (documentação) | https://equidados-api.onrender.com/docs | Sistemas, com uma chave de acesso no cabeçalho `X-API-Key` |
| **MLflow** (treino do modelo) | https://equidados-mlflow.onrender.com | Qualquer pessoa, para consultar experimentos e métricas |

**Para entrar no painel:** abra o endereço, clique em **Entrar** e escolha a conta Google do e-mail que um administrador cadastrou. Cada pessoa vê o que o seu perfil permite (analista, administrador ou super administrador; veja o [Manual do usuário](docs/manual/MANUAL_DO_USUARIO.pdf)). Sem cadastro, aparece "Acesso não autorizado": peça acesso à equipe do projeto pela página Equipe do [site do projeto](https://sites.google.com/cesar.school/equidados/sobre-o-projeto). Para só olhar os números, o **site do cliente** não pede login.

### Acesso de demonstração (sem Google)

O guia [Primeiro acesso, passo a passo](docs/manual/EquiDados_Primeiro_acesso.pdf) (PDF) mostra, com imagens de cada tela, os dois caminhos: **acesso via e-mail** (conta Google) e **acesso com conta de demonstração**.

Para quem não consegue usar o login Google (por exemplo, numa rede que bloqueia o Google), a equipe pode criar uma **conta de demonstração** com usuário e senha. O usuário e a senha são enviados por um canal privado, **nunca** por este README, pelo site ou por grupo.

**Para entrar:**
1. Abra https://equidados-app.onrender.com e espere a tela de entrada (o primeiro acesso pode levar cerca de 1 minuto).
2. Abaixo do botão Entrar, clique em **Acesso de demonstração (usuário e senha)**.
3. Digite o usuário e a senha recebidos e clique em **Entrar na demonstração**.
4. Ao terminar, clique em **Sair**, no fim da barra lateral.

**Como a conta funciona:**
- Vale por **tempo limitado** (de 1 a 30 dias; a equipe informa a data) e pode ser desativada a qualquer momento. Vencida ou desativada, a sessão aberta termina na hora.
- Fica aberta em **um lugar por vez**: entrar em outro navegador encerra a sessão anterior, com o aviso "A sessão de demonstração foi encerrada". Recarregar a página inteira (F5) também pede o login de novo.
- Depois de **5 senhas erradas** seguidas, espere 1 minuto antes de tentar de novo.
- Tem o **acesso completo** do perfil dela: todas as telas, importar dados, gestão de dados e cadastro de usuários. Tudo o que ela fizer na tela Usuários fica registrado no histórico com o identificador da conta.

**Para a equipe (criar, listar e desativar), com a conexão dona do banco:**
```powershell
python -m src.db.acesso_demo criar <usuario> --papel super_admin --dias 7 --por <e-mail do super admin> --senha-em <arquivo>
python -m src.db.acesso_demo listar
python -m src.db.acesso_demo desativar <usuario> --por <e-mail do super admin>
```
A senha gerada vai só para o arquivo de `--senha-em` (apague-o depois de enviar a senha). Ao encerrar a demonstração, revise as contas que ela cadastrou ou alterou (`app.log_usuario`, `admin_email = demo-<usuario>@equidados.invalid`): elas continuam valendo depois que a conta de demonstração é desativada. Criar de novo o mesmo usuário gera outra senha, renova a validade e encerra a sessão aberta. Criar e desativar ficam registrados no histórico de usuários.

**Bom saber:**
- Os números são **dados estatísticos** de demonstração (veja abaixo, em "Como chegamos lá"): mostram que a solução funciona, mas não representam o Recife.
- Os serviços estão no plano gratuito do Render e dormem quando ninguém usa: o primeiro acesso pode levar **cerca de 1 minuto**. Não é erro.
- Esta publicação roda nas contas do grupo (Render e Neon, planos gratuitos) e serve de **demonstração**. Para trabalhar com o dado real do PEC, o sistema deve rodar na infraestrutura da Secretaria; o caminho para publicar está na [Referência técnica](docs/REFERENCIA_TECNICA.md) e em [cloud/](cloud/README.md).

## Como chegamos lá

O ponto de partida são os dados públicos do Recife e do Brasil: o cadastro das unidades e equipes (CNES), o Censo e o portal Dados Recife. Eles são atualizados todo mês e só entram no sistema depois de conferidos.

Os atendimentos em si vêm do prontuário eletrônico (PEC), que é sigiloso e ainda não chegou até nós. Por isso, hoje o painel funciona com **dados estatísticos**: atendimentos criados por computador, que seguem as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) sobre as equipes reais. Eles servem para provar que a solução funciona, **mas não dizem nada sobre o Recife de verdade**. O painel avisa isso em todas as telas, e quando o dado real chegar, o mesmo sistema passa a funcionar com ele.

Tudo fica guardado em um banco de dados em nuvem, e o painel, a API, o site e o modelo conversam com ele de forma controlada. Só pessoas autorizadas entram no painel, e cada pessoa vê apenas o que o seu perfil permite.

## Cada área tem a sua história

A solução tem quatro áreas, e cada uma tem um texto próprio explicando o que é, por que está assim e como funciona:

| Área | A pergunta que responde | Leia |
|---|---|---|
| **Machine Learning** | Quais equipes vão precisar de ajuda no mês que vem? | [ml/](ml/README.md) |
| **Inferência estatística** | Podemos confiar nos números que o painel mostra? | [inferencia/](inferencia/README.md) |
| **Banco de dados** | Como os dados são organizados, protegidos e atualizados? | [banco_de_dados/](banco_de_dados/README.md) |
| **Cloud** | Onde cada peça roda e como o código chega ao ar? | [cloud/](cloud/README.md) |

## Como rodar

**A solução de Machine Learning, sem banco e sem segredos** (o caminho para avaliar o trabalho de Machine Learning I). Basta ter o Docker instalado:

```bash
git clone https://github.com/fccbl/etl-equidade-saude-recife.git
cd etl-equidade-saude-recife
docker compose up --build
```

Quando terminar de construir (cerca de 3 minutos, porque o MLflow treina os modelos na construção), abra:

| Serviço | Endereço | O que mostra |
|---|---|---|
| MLflow | http://localhost:5000 | 5 experimentos, métricas e 3 modelos registrados |
| Dashboard de ML | http://localhost:8501 | Previsões, comparação de modelos, KPI justo e métricas do Projeto 3 |
| Notebooks | http://localhost:8888 | Análise exploratória (`01_eda`) e modelagem (`02_modelagem`) |

Para parar: `Ctrl+C` e depois `docker compose down`.

**O aplicativo completo** (painel com login, banco e API) precisa de um banco Postgres e de credenciais, que não ficam no repositório. Com Python 3.13 e um `.env` com `NEON_DATABASE_URL` apontando para o seu banco de desenvolvimento:

```bash
python -m venv venv
venv\Scripts\activate                 # no Linux ou macOS: source venv/bin/activate
pip install -r requirements-dev.txt
python -m src.db.migrar               # cria as tabelas
python -m src.etl.carregar_api        # carrega os dados públicos
python -m src.mock_service.carregar_mock --cenario base --seed 2026   # gera os dados estatísticos
python -m ml.executar --fonte mock    # treina o modelo e grava o resultado no banco
python -m src.db.usuarios adicionar voce@instituicao.org admin   # cadastra o seu e-mail (papel analista ou admin)
set EQUIDADOS_MODO_DEV=1              # no PowerShell: $env:EQUIDADOS_MODO_DEV="1"; troca o login Google por um seletor de e-mail
streamlit run streamlit_app.py        # painel em http://localhost:8501
python -m pytest -q tests             # testes automáticos
```

Os detalhes (variáveis de ambiente, API, publicação) estão na [Referência técnica](docs/REFERENCIA_TECNICA.md).

## Para quem quer ir além

| Quero... | Abra |
|---|---|
| Aprender a usar o painel | [Manual do usuário](docs/manual/MANUAL_DO_USUARIO.pdf) |
| Ver todas as áreas e os documentos | [docs/README.md](docs/README.md) |
| Rodar o projeto no meu computador, ver a API e a publicação | [Referência técnica](docs/REFERENCIA_TECNICA.md) |
| Contribuir com o código | [Guia de contribuição](docs/CONTRIBUINDO.md) |
| Entender o plano original e as decisões | [docs/projeto/PLANO_V2.md](docs/projeto/PLANO_V2.md) |

## Licença

O código está sob a [licença MIT](LICENSE): pode ser usado, alterado e redistribuído, mantendo o aviso de autoria. Ela não cobre o que não é da equipe: os scripts de `inferencia/validacao/` são cópia fiel do material da disciplina e seguem os termos de quem os escreveu, e os dados públicos de `data/bronze/` (CNES, IBGE, Dados Recife) seguem os termos das fontes. Os dados de atendimento do repositório são sintéticos.

## Em que ponto estamos

O painel, a API, o site e o modelo já estão no ar, e o sistema passa por testes automáticos a cada alteração. O que falta é só o dado real do PEC: assim que a Secretaria o liberar, ele entra pela importação e o painel passa a mostrar a realidade do Recife.
