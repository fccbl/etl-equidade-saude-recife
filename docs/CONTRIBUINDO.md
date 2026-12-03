# Guia para quem vai alterar o código

## Antes de começar
1. Leia o [índice de documentação](README.md) e o README da área que você vai mexer.
2. Crie o ambiente (Windows; no Linux/Mac troque a linha de ativação):
   ```powershell
   python -m venv venv; venv\Scripts\activate
   pip install -r requirements-dev.txt
   copy .env.example .env      # preencha NEON_DATABASE_URL com a conexão do SEU banco de desenvolvimento
   ```
3. Nunca use o banco de produção para desenvolver. Crie uma **branch do Neon** a partir da `production` (o plano gratuito limita a 10 branches e 1 GB).

## Fluxo de trabalho
1. Crie uma branch a partir do `main`: `git checkout -b nome-curto-do-assunto`.
2. Faça a alteração **e o teste correspondente**.
3. Rode `python -m pytest -q tests` (os testes de banco precisam do `.env`; sem ele são pulados) e `python scripts/checar_antes_do_push.py` (confere dado pessoal, segredos e migrações).
4. Abra um Pull Request para o `main`. O CI (`.github/workflows/ci.yml`) migra o banco de teste e roda todos os testes.
5. O merge só acontece com o **CI verde** e com a autorização de quem coordena o repositório. O `main` vai para o ar sozinho (Render reconstrói os serviços em 3 a 5 minutos).

## Regras que não podem ser quebradas
- **Segredos nunca vão para o git.** Conexões do banco, chaves da API e do login Google ficam no `.env` local, nos segredos do GitHub e nas variáveis do Render.
- **Nenhum dado pessoal no repositório** (nome, CPF, CNS, telefone, endereço). O `checar_antes_do_push.py` e `tests/test_lgpd_bronze.py` ajudam a barrar isso.
- **Migrações são append-only.** Nunca edite uma migração já aplicada em `src/db/migracoes/`; crie a próxima (`NNN_nome.sql`, ou `NNN_nome.por_fonte.sql` para valer nos três schemas de fonte). O número define a ordem.
- **O app, a API e o ML só leem views**, nunca tabelas diretas. Se a tabela mudar, ajuste a view.
- **Regras de negócio sensíveis ficam também no banco** (triggers, funções), não só na tela: a tela esconde, o banco confere.
- **O objetivo é priorizar equipes, nunca avaliar pessoas.** Não crie rankings nem relatórios por profissional individual.
- **Contagens pequenas** (abaixo de 30 atendimentos na tela, abaixo de 10 na API) são marcadas como instáveis ou suprimidas.

## Convenções
- Código, pastas e tabelas em `snake_case`, em português e sem acento. Papéis do banco com prefixo `v2_`.
- Comentários explicam o **porquê**, não o que o código já diz.
- A fonte de dados no app se chama **Pública** (`api`), **Dados estatísticos** (`mock`, sintético) e **PEC** (`pec`, real). O nome técnico (`mock`) permanece no código e no banco.
- Taxas: "completude" de orientação e gênero é a **taxa de pergunta** (Sim ou Não); "Não" é resposta válida.

## Onde mexer para cada tipo de pedido
| Preciso... | Área | Comece por |
|---|---|---|
| Criar ou alterar tabela, view, função, trigger | Banco de dados | [banco_de_dados/GUIA_TECNICO.md](../banco_de_dados/GUIA_TECNICO.md) |
| Mudar o formato do arquivo do PEC | Banco de dados | `src/importer/contrato.py` |
| Treinar, trocar ou avaliar um modelo | ML | [ml/README.md](../ml/README.md) |
| Mudar parâmetros ou cenários do dado sintético | Inferência | [inferencia/README.md](../inferencia/README.md) |
| Mudar uma tela do painel | `src/app/paginas/` | menu em `streamlit_app.py` |
| Criar ou mudar rota da API | Cloud | [cloud/GUIA_TECNICO.md](../cloud/GUIA_TECNICO.md) |
| Mudar o site do cliente | Cloud | `web/` |
| Mudar deploy, variáveis ou rotinas agendadas | Cloud | `render.yaml`, `.github/workflows/` |

## Se o CI quebrar
- **`password authentication failed` ou `permission denied` na etapa "Migrar o banco de teste":** o segredo `NEON_DATABASE_URL_CI` aponta para uma branch de teste apagada ou sem privilégios. Veja [cloud/README.md](../cloud/GUIA_TECNICO.md#ci-e-banco-de-teste).
- **Teste de validação com muitos testes fora da tolerância:** a branch de teste está desatualizada em relação à produção.
- **Dois CIs ao mesmo tempo:** os testes de banco rodam um por vez; um pode esperar o outro.
