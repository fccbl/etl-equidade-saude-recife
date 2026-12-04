# Validação local, antes de subir para o GitHub

Roteiro para conferir **tudo** na sua máquina. Nada aqui envia nada para a internet além de consultas ao seu banco Neon e,
no item 6, a leitura de APIs públicas. O repositório ainda **não tem remote**: todos os commits são locais.

Tempo estimado: 40 a 60 minutos (a suíte de testes leva cerca de 4 minutos).

## 1. Ambiente (uma vez)
```powershell
cd equidade-saude-recife-v2
python -m venv venv
venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env        # se ainda não existir; preencha a conexão do banco da v2
```
O `.env` precisa de `NEON_DATABASE_URL` (conta dona do banco da v2). As duas variáveis `NEON_DATABASE_URL_LEITURA` e
`NEON_DATABASE_URL_IMPORTADOR` são os logins limitados do app; em desenvolvimento são opcionais.

## 2. Verificação automática (o que dá para provar com um comando)
```powershell
python scripts/checar_antes_do_push.py --testes
```
Esperado: **todos OK**, com a suíte de testes passando. As checagens: nada pendente de commit; `.env` e `secrets.toml` fora do git;
nenhuma senha no histórico inteiro; **nenhum CPF, e-mail ou telefone no histórico**; nenhum arquivo grande; e-mail único dos autores;
banco acessível com as 9 migrações aplicadas.

> **Hoje esse comando acusa 1 FALHA e 1 AVISO, e é esperado:** o histórico local ainda tem os CPFs de diretores clínicos dos
> dados brutos do CNES (nos commits antigos), e os commits têm dois e-mails de autor diferentes. Resolva no item 8 **antes do push**.

## 3. Rodar o app
```powershell
$env:EQUIDADOS_MODO_DEV = "1"         # só desenvolvimento: permite escolher o usuário na barra lateral (não é login)
python -m src.db.usuarios adicionar seu.email@exemplo.org admin
python -m src.db.usuarios adicionar outro.email@exemplo.org analista
streamlit run streamlit_app.py        # abre em http://localhost:8501
```
Na barra lateral, escolha o usuário em "Entrar como". Como **analista** a página *Importar dados* não aparece; como **administrador** aparece.

## 4. O que você deve ver em cada página (fonte *Dados estatísticos*, cenário `base`)
| Página | Valores de hoje |
|---|---|
| **Visão geral** | 525 unidades · 830 equipes · 415 equipes ESF ativas · 8 distritos. Tabela "Atualização dos dados públicos" toda *Em dia*. |
| **Equidade e qualidade** | Aviso *Dados SINTÉTICOS* no topo. 54.406 atendimentos · raça/cor ~74,5% · deficiência ~76,3% · orientação e gênero (10+) ~47,6% e ~47,8% · recusa ~3,4%. Mapa muda ao trocar o indicador; distritos com n < 30 ficam cinza. |
| **Equipes** | Faixas de raça/cor (≥ 30 atendimentos): Baixa 32 · Moderada 203 · Alta 180. Clicar numa linha abre a evolução mensal. |
| **Risco** | Mês previsto 2026-09 · 83 de 415 equipes em risco alto · AUC ~0,96 · **AUC do controle negativo ~0,51** · texto dizendo que o modelo praticamente empata com a média histórica. |
| **Validação** | 26 testes · 1 fora da tolerância (Deficiência · Auditiva, p ≈ 0,04, esperado pelo acaso: 26 testes a 5% rejeitam ~1,3 por sorte) · os 4 testes globais (χ²) não rejeitam. A referência de deficiência respeita a idade (Censo 2022 por faixa etária). |
| **Conciliação** | Bate 24 · Diferença conhecida 2 · Em aberto 2 · Método diferente 8 · Referência externa 4. A coluna Observação explica cada diferença (o 71.401 fica em aberto, sem pergunta na tela). |
| **Metodologia** | Tabela de rastreabilidade (Etapa 04, aulas 9 e 10) e botões para baixar os scripts originais. |

Troque o seletor **Fonte de dados** para *Pública* e *PEC*: as páginas de equidade explicam que não há atendimentos nessas fontes.

## 5. A importação pela tela (a única coisa que os testes automáticos não cobrem)
```powershell
python -m src.mock_service.amostra --saida amostra_importacao.csv --linhas 200     # CSV 100% sintético
```
1. Entre como **administrador** → *Importar dados* → envie `amostra_importacao.csv` → **Enviar e validar**: deve aparecer *200 linhas válidas*.
2. **Publicar lote** → troque a fonte para **PEC**: os dados aparecem em *Equidade e qualidade*.
3. Envie o **mesmo arquivo de novo**: deve dizer *Arquivo já recebido*.
4. Em *Lotes*, **Reverter lote**: os dados somem da fonte PEC.
5. Envie um arquivo com uma coluna `nome` (edite o cabeçalho): deve ser **rejeitado** com a mensagem de LGPD.

Limpeza dos dados de teste (SQL no editor do Neon, banco `equidade_v2`, como dono):
```sql
DELETE FROM pec.pessoa_deficiencia WHERE id_pessoa IN (SELECT id_pessoa FROM pec.pessoa WHERE id_externo LIKE 'SINT-%');
DELETE FROM pec.atendimento WHERE id_externo LIKE 'SINT-%' OR id_externo LIKE '%#rev%';
DELETE FROM pec.pessoa WHERE id_externo LIKE 'SINT-%' OR id_externo LIKE '%#rev%';
DELETE FROM app.import_lote WHERE usuario_email = 'seu.email@exemplo.org';
```

## 6. Atualização dos dados públicos (opcional, ~15 minutos)
```powershell
python -m src.etl.atualizar_api --sem-carga      # extrai CNES/IBGE/Dados Recife, valida e registra; não mexe no banco de dados do app
python -m src.core.frescor --verificar           # idade de cada conjunto; sai com código 1 se algum passou do limite
```
Os arquivos novos de `data/bronze` **não trazem dado pessoal** (o extrator remove CPF, e-mail e telefone).

## 7. Simular o ambiente de produção (opcional)
```powershell
$env:EQUIDADOS_AMBIENTE = "producao"; Remove-Item Env:\EQUIDADOS_MODO_DEV -ErrorAction SilentlyContinue
streamlit run streamlit_app.py
```
Deve mostrar **só a tela "Acesso restrito"** (sem páginas), ou recusar iniciar se houver a conexão do dono no ambiente. É o comportamento esperado.

## 8. Antes do push (obrigatório)
1. **Decida o e-mail que ficará público** nos commits. Se for sua conta pessoal, use o endereço `noreply` do GitHub
   (github.com → Settings → Emails → "Keep my email addresses private").
2. **Histórico limpo**: nos commits antigos havia CPF, e-mail e telefone (arquivos de detalhe do CNES). O histórico foi reescrito antes do
   primeiro push; `python scripts/checar_antes_do_push.py` confere que não há dado pessoal em nenhum commit.
3. Rode `python scripts/checar_antes_do_push.py --testes` de novo: tudo OK.
4. No GitHub: crie um repositório **vazio e privado** (sem README). **Confirme que ficou privado ANTES do push**: ao criar, a opção
   *Private* precisa estar marcada (o padrão pode ser *Public*). Depois:
   ```bash
   git remote add origin https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
   git branch -M main
   python scripts/checar_antes_do_push.py     # a checagem "Repositorio do GitHub e privado" deve estar OK
   git push -u origin main
   ```
   A checagem consulta a API do GitHub **sem login**: se o repositório responder, ele é público e a checagem **falha** (o repositório
   já existe vazio antes do push, então dá para saber antes de enviar qualquer coisa). Se precisar torná-lo privado depois:
   Settings → Danger Zone → Change repository visibility.
5. No repositório → *Settings → Secrets and variables → Actions*: `NEON_DATABASE_URL_V2` (conexão do dono do banco da v2) e, se quiser,
   `NEON_DATABASE_URL_CI` (de uma **branch de teste** do Neon, porque os testes criam e removem dados).
6. *Actions → Atualizar fontes públicas → Run workflow*, para ver o primeiro ciclo funcionando.
7. Para colocar no ar, siga `cloud/PUBLICACAO.md`.

## 9. O que só você consegue validar
Já validado por mim em 20/11/2026: o app num navegador (todas as páginas), o `docker build` e a execução do contêiner em produção.
Em 21/11/2026: o segredo `NEON_DATABASE_URL_V2` e o workflow "Atualizar fontes públicas" rodando de ponta a ponta no GitHub.
Ficam com você:
- O login real com Google (precisa das credenciais OAuth).
- A importação pela tela, com o seu próprio olhar (item 5): o fluxo foi validado pelas mesmas funções que a tela usa.

## 10. Repositório antigo (v1)
A v1 (`etl-equidade-saude-recife`) **já tem remote** (`fccbl/etl-equidade-saude-recife`) e, no commit dos dados brutos, os mesmos
arquivos do CNES **com CPF de diretores clínicos, e-mails e telefones**. Se esse repositório for público, avalie remover esses dados
dele também. A limpeza da v2 não afeta a v1.

## Base sintética: o que a produção tem a mais que o gerador
Em 22/11/2026 a base `mock` da produção recebeu ajustes feitos por scripts SQL fora do repositório (cópias dos valores antigos nos esquemas
`ajuste_idade` e `ajuste_deficiencia`): idades redistribuídas e **deficiência sorteada pela taxa da faixa etária** (Censo 2022, SIDRA 10125).
O gerador (`src/mock_service/gerador.py`) já sorteia a deficiência por faixa etária (parâmetros `aula09-2026.2`), mas **não reproduz a
redistribuição de idades**: regerar a base com `python -m src.mock_service.carregar_mock` dá outra mistura de idades (média ~41,7 anos contra ~38,4 na produção).
Não regere a base da produção sem antes refazer esse passo e testar numa branch do Neon.
