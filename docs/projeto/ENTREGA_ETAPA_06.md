# EquiDados v2 · Etapa 06 · Interface funcional com painel (versão final)

Documento de entrega. Explica **como a aplicação foi feita**, onde cada requisito da Etapa 06 está atendido e como conferir.

- Repositório: https://github.com/Rodrigo300511/Equidados-v2 (branch `main`)
- Demonstração publicada: https://equidados-app.onrender.com (plano gratuito: na primeira visita o servidor leva cerca de 1 minuto para acordar; o acesso exige login Google de um e-mail cadastrado, veja a seção 8)
- Tema: equidade em saúde na Atenção Primária do Recife (raça/cor, deficiência, orientação sexual e identidade de gênero nos atendimentos do PEC/e-SUS), projeto da Secretaria de Saúde do Recife.

## 1. Visão geral da arquitetura

```
 CNES / IBGE / Dados Recife ──► ETL (GitHub Actions) ─┐
 Mock (dados sintéticos) ─────────────────────────────┼─►  Neon PostgreSQL  ──►  App Streamlit (painel)
 Arquivo do PEC (importação pelo admin) ──────────────┘    schemas api | mock | pec | app
```

- **Banco: PostgreSQL (Neon).** Quatro schemas. `api`, `mock` e `pec` têm o **mesmo contrato** (mesmas tabelas e views): dados públicos reais (território e Censo), dados **sintéticos** de atendimento e dado real importado do PEC. `app` guarda usuários, lotes de importação, execuções do modelo de ML e as fontes.
- **Aplicação: Streamlit** (Python). O painel só consulta **views** do contrato, então qualquer fonte pode ser escolhida na barra lateral sem mudar o código.
- **Migrações versionadas** em `src/db/migracoes/` (001 a 012), aplicadas por `python -m src.db.migrar`. Cada arquivo é registrado em `app.schema_migracoes` e roda uma única vez.
- **Segurança em camadas:** login OIDC (Google) com portão antes de qualquer página; papéis do app (`analista` só consulta, `admin` também altera dados e gerencia usuários); papéis do banco (`v2_leitura`, `v2_importador`) sem escrita direta nas tabelas.

## 2. Modelo de dados (tabelas e views)

Tabelas principais de cada schema de fonte (`src/db/migracoes/002_contrato.por_fonte.sql`):

| Grupo | Tabelas |
|---|---|
| Território | `distrito_sanitario`, `unidade_saude`, `equipe_saude`, `microarea` |
| Categorias (ficha e-SUS) | `raca_cor`, `identidade_genero`, `orientacao_sexual`, `deficiencia`, `tipo_atendimento`, `tipo_profissional` |
| Núcleo | `pessoa`, `pessoa_deficiencia`, `atendimento` |
| Referência | `censo_raca_cor`, `censo_deficiencia`, `ref_populacao_negra_distrito`, `populacao_bairro` |
| Regras da Etapa 05 | `log_auditoria`, `plano_capacitacao_equipes` |

Views (Etapas 03 e 04): `v_atendimentos`, `v_equipes`, `vw_equidade_distrital`, `vw_completude_por_equipe`, `v_populacao_distrito`.

## 3. Requisitos da Etapa 06 e onde estão atendidos

| Requisito | Como foi atendido | Onde ver |
|---|---|---|
| **CRUD de ao menos 4 tabelas** | Página **Gestão de dados → Cadastros (CRUD)**: criar, listar (com busca ou filtro), editar e excluir em **`unidade_saude`, `equipe_saude`, `pessoa` e `atendimento`**. | `src/app/paginas/gestao_dados.py` (tela), `src/app/gestao_dados.py` (acesso ao banco), `src/db/migracoes/012_gestao_dados_mock.sql` (funções `mock.gd_*`) |
| **Funções, procedimentos e triggers integrados à interface** | Aba **Procedimentos**: executa `sp_atualizar_atendimento` e `sp_planejar_capacitacao_com_cursor` com parâmetros e mostra o efeito. Aba **Funções**: chama `fn_classificar_completude` e `fn_percentual_preto_ou_pardo_distrito`. Aba **Triggers e auditoria**: demonstra `trg_limpar_dados_lgbtqiapn_menor_10` (mostra o valor enviado × o gravado) e exibe o `log_auditoria` gravado por `trg_auditar_*`, com filtro por tabela. | Mesmos arquivos; objetos criados em `003_regras_etapa04.por_fonte.sql` |
| **Consultas e views das Etapas 03 e 04 na interface, com filtros** | `vw_completude_por_equipe` na página **Equipes** (filtros de distrito, faixa e mínimo de atendimentos; clique na linha mostra a evolução mensal). `vw_equidade_distrital` na página **Consultas** (filtro de distrito, indicadores, gráficos e tabela). As **4 consultas avançadas da Etapa 04** estão na página **Consultas avançadas**: anti join (equipes sem atendimento na janela), full outer join (distritos do cadastro × distritos com atendimento), e 2 subconsultas escalares (equipes acima da média; distritos acima da proporção municipal de uma categoria de raça/cor), cada uma com parâmetro, gráfico, Excel e o SQL à vista. | `src/app/paginas/equipes.py`, `src/app/paginas/consultas.py`, `src/app/paginas/consultas_avancadas.py`, `src/app/consultas_avancadas.py` |
| **Apresentação visual clara** | Cartões de indicadores, gráficos de barras e de linhas, barras de progresso por taxa, mapa por distrito, selo de fonte (sintética ou real) e legendas de leitura. | Todas as páginas |
| **Dashboard estatístico integrado, sobre dados do banco** | Páginas **Visão geral** (território, população por raça/cor e deficiência), **Equidade e qualidade** (taxas por profissional, distrito e mês, com intervalo de confiança de Wilson), **Equipes**, **Risco** (modelo de ML) e **Validação** (testes estatísticos de aderência das proporções). Todos os números vêm de consultas SQL às views. | `src/app/paginas/*.py`, `src/app/dados.py` |
| **Gráficos estatísticos (ao menos 6), sobre dados do banco** | Página **Estatística**: (1) histograma das equipes com média e mediana; (2) boxplot por distrito; (3) média ± desvio padrão por distrito; (4) rosca de frequência por faixa; (5) dispersão com reta de regressão e r de Pearson/Spearman (eixos à escolha); (6) matriz de correlação; (7) tendência mensal com faixa de ± 1 desvio padrão e teste da inclinação. Indicadores: média, mediana, moda (classe modal), variância, desvio padrão, CV, quartis e assimetria, com tabela e Excel. Filtros: indicador, período, distrito e mínimo de atendimentos. | `src/app/paginas/estatistica.py` (tela), `src/app/descritiva.py` (cálculos, testados em `tests/test_app_descritiva.py`), `dados.equipe_mes` (consulta a `v_atendimentos`) |
| **Indicadores resumidos** | Total de atendimentos, percentuais de preenchimento, equipes por faixa, atendimentos dos últimos 90 dias, equipes em risco alto. | Visão geral, Equidade, Consultas, Risco |
| **Distribuições e comparativos** | Raça/cor × Censo, observado × referência por distrito, equipes por tipo, unidades por distrito. | Visão geral, Consultas |
| **Tendências temporais** | Evolução mensal das taxas por equipe e no conjunto, e previsão de risco do próximo mês. | Equidade, Equipes, Risco |
| **Visualizações interativas** | Filtros por distrito, faixa, profissional, indicador, período (mês inicial e final na Evolução mensal) e fonte; seleção de linhas; tabelas ordenáveis. | Todas as páginas |

## 4. Como o CRUD foi construído (e por que assim)

1. **Só sobre dados estatísticos.** O CRUD age no schema `mock`. Os dados reais (`api` do CNES/IBGE e `pec` do PEC) não são editáveis pela interface, pois são fonte oficial ou dado sensível. Isso também preserva a modularidade: `DROP SCHEMA mock CASCADE` remove os dados sintéticos **e** as funções do CRUD.
2. **A escrita passa por funções do banco, não por SQL da tela.** A migração 012 cria `mock.gd_salvar_*`, `mock.gd_excluir_*` e outras, todas `SECURITY DEFINER`. Cada função:
   - reconfere no banco se quem chama é **admin ativo** (`app.usuario_papel`), mesmo que a tela já esconda a página;
   - valida referências (equipe, unidade, categorias) e regras (datas, idade de 0 a 120, orientação só se a pessoa deseja informar);
   - devolve mensagens claras de erro, inclusive ao excluir registro que tem dependentes (por exemplo, pessoa com atendimentos).
3. **Nenhum login do app tem escrita direta.** O login de leitura não consegue sequer executar essas funções; o login do importador só tem `EXECUTE`, e `PUBLIC` foi revogado.
4. **Auditoria.** Triggers gravam em `log_auditoria` a imagem anterior e a posterior de cada linha alterada, nas quatro tabelas do CRUD. A tabela não é legível pelos logins do app: a tela lê o log por uma função que também exige admin.
5. **Atualização do atendimento.** O procedimento `sp_atualizar_atendimento` altera atendimento, pessoa e deficiência de uma vez; a aba **Procedimentos** o executa e mostra a linha resultante.

## 5. Funções, procedimentos e triggers (Etapa 05) usados na interface

| Objeto | O que faz | Na interface |
|---|---|---|
| `fn_classificar_completude(pct)` | Faixa Baixa (< 50), Moderada (< 80) ou Alta; recusa valor fora de 0 a 100 | Aba Funções; usada nas faixas da página Equipes |
| `fn_percentual_preto_ou_pardo_distrito(distrito)` | % de pretos e pardos entre os registros com raça/cor do distrito | Aba Funções |
| `sp_atualizar_atendimento(...)` | Atualiza data, tipo, turno, raça/cor e deficiência de um atendimento | Aba Procedimentos |
| `sp_planejar_capacitacao_com_cursor(vagas)` | Usa **cursor** para alocar sessões de capacitação por distrito, das equipes de menor completude para as de maior, respeitando as vagas | Aba Procedimentos (resultado em tabela, com filtro) |
| `trg_limpar_dados_lgbtqiapn_menor_10` (BEFORE INSERT/UPDATE em `pessoa`) | Apaga orientação, identidade de gênero e nome social de menores de 10 anos | Aba Triggers (mostra enviado × gravado) |
| `trg_auditar_*` (AFTER INSERT/UPDATE/DELETE) | Grava o histórico em `log_auditoria` | Aba Triggers e auditoria |

## 6. Decisões de qualidade e de ética de dados

- **Taxa de pergunta:** para orientação sexual e identidade de gênero, "Não deseja informar" é resposta válida, não falta de preenchimento. O indicador mede se a equipe **perguntou**.
- **Regra etária:** orientação e gênero só valem para 10 anos ou mais; é imposta pelo banco (trigger), não pela tela.
- **n mínimo e intervalo de confiança:** taxas com menos de 30 registros aparecem como "n insuficiente"; as demais trazem IC 95% de Wilson. Equipes, não pessoas, são o alvo das análises.
- **Dado sintético sempre identificado:** a fonte `mock` leva um aviso permanente de "dados sintéticos". Nunca representa pessoas reais.
- **LGPD:** a tabela de auditoria não é legível pelo app; o dado real do PEC só entra por importação feita por administrador, com validação e possibilidade de reverter o lote.

## 7. Como foi verificado

- **Testes automatizados** em `tests/` (pytest), executados a cada push pelo GitHub Actions (`.github/workflows/ci.yml`), que migra um banco de teste antes de rodar. Para esta etapa: `tests/test_gestao_dados.py` cobre o CRUD das quatro tabelas, os erros de integridade, o procedimento, a função, o trigger de menores de 10 anos, o log de auditoria e as permissões (analista não escreve; o login de leitura não executa as funções de escrita).
- **Checagens manuais em produção** após aplicar a migração: o login do importador executa a função e ela recusa quem não é admin; o login de leitura recebe `permission denied`.

## 8. Como executar e conferir

Localmente (Windows):

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env                       # preencher NEON_DATABASE_URL (banco do projeto)
python -m src.db.migrar                      # cria/atualiza schemas, views, funções e triggers
python -m src.etl.carregar_api               # carrega os dados públicos
python -m src.mock_service.carregar_mock --cenario base --seed 2026    # dados sintéticos
$env:EQUIDADOS_MODO_DEV = "1"                # só desenvolvimento: escolhe o usuário na barra lateral
python -m src.db.usuarios adicionar seu.email@exemplo.org admin
streamlit run streamlit_app.py               # http://localhost:8501
python -m pytest -q tests                    # testes (os de banco exigem o .env)
```

Roteiro rápido de conferência (entrar como **admin**, fonte **Dados estatísticos**):

1. **Visão geral** e **Equidade e qualidade**: indicadores, gráficos e filtros.
   Em **Estatística**, troque o indicador, o período e o distrito e veja média, mediana, moda, desvio padrão e os 7 gráficos mudarem.
2. **Consultas**: filtre distritos e veja observado × referência.
3. **Gestão de dados → Cadastros**: crie uma unidade, uma equipe, uma pessoa e um atendimento; edite; tente excluir a unidade com equipe (o banco recusa com mensagem); exclua na ordem inversa.
4. **Gestão de dados → Procedimentos**: execute `sp_atualizar_atendimento` num atendimento criado; gere o plano de capacitação.
5. **Gestão de dados → Triggers e auditoria**: execute a demonstração (os campos de orientação, gênero e nome social voltam vazios) e veja no log as operações dos passos anteriores.
6. Entrar como **analista**: as páginas *Gestão de dados*, *Importar dados* e *Usuários* não aparecem.

Na demonstração publicada o acesso é por login Google de e-mail previamente cadastrado por um administrador; para avaliação, o administrador cadastra o e-mail do avaliador na página *Usuários*.

## 9. Limites conhecidos

- O CRUD não altera os dados reais, por decisão de projeto (seção 4). O modelo de ML e o dashboard de equidade usam atendimentos sintéticos enquanto o arquivo real do PEC não é importado.
- O plano gratuito do Render dorme após alguns minutos sem acesso; o primeiro carregamento demora.
- Além dos requisitos da etapa, o repositório inclui uma API de leitura (`src/api/`) e uma tela web estática (`web/`), descritas no README; não fazem parte da avaliação desta etapa.

## 10. Mapa do código

```
streamlit_app.py            entrada do app: navegação, login, páginas por papel
src/app/paginas/            uma página por arquivo (visão geral, equidade, equipes, consultas, risco, gestão de dados, ...)
src/app/dados.py            consultas do painel (views, papel de leitura, cache)
src/app/descritiva.py       medidas de posição e dispersão, correlações e tendência (página Estatística)
src/app/gestao_dados.py     CRUD, procedimentos, funções e triggers (chama as funções mock.gd_*)
src/db/migracoes/           001-012: contrato, regras da Etapa 05, importação, ML, usuários, gestão de dados
src/core/                   configuração, fontes, papéis e permissões
src/etl/ src/extract/       extração e carga dos dados públicos
src/ml/                     modelo de risco de baixo preenchimento (MLflow)
tests/                      testes automatizados
```
