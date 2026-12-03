# Guia técnico: banco de dados

## O que é
Postgres serverless no **Neon**, database `equidade_v2`, dono `v2_owner`. O SQL é escrito à mão, **sem ORM** (o SQLAlchemy só executa o texto). Triggers, funções e procedures valem para qualquer cliente que conecte.

## Schemas
| Schema | Conteúdo |
|---|---|
| `api` | Dados públicos (CNES, IBGE, Dados Recife): território e linha de base, sem atendimentos |
| `mock` | Dados estatísticos **sintéticos** de atendimentos (mostrados no app como "Dados estatísticos") |
| `pec` | Dado real importado pelo administrador (sensível, LGPD) |
| `app` | Da aplicação: usuários e papéis, logs, lotes de importação, execuções de ML, chaves da API, metadados das fontes |

`api`, `mock` e `pec` têm **as mesmas tabelas e views** (mesmo contrato). Trocar a fonte no app é trocar o `search_path`; a aplicação não sabe de qual fonte está lendo.

## Modelo de dados
Território em cadeia: distrito sanitário > unidade > equipe > micro-área. A **pessoa** pertence a uma equipe e a uma micro-área; o **atendimento** é a unidade de observação. Tabelas de domínio: raça/cor, deficiência (N para N com a pessoa), orientação sexual, identidade de gênero, tipo de atendimento e de profissional. Tabelas de referência trazem o Censo.

## Views (o contrato com o resto do sistema)
O app, a API e o ML **só leem views**: `v_atendimentos`, `v_equipes`, `v_pessoa_ficha`, `v_unidades_mapa`, `vw_equidade_distrital`, `vw_completude_por_equipe`.

## Regras no banco
- Trigger que limpa orientação sexual e identidade de gênero de menores de 10 anos (`trg_limpar_dados_lgbtqiapn_menor_10`).
- Auditoria de pessoa, atendimento, unidade e equipe em `log_auditoria`; mudanças de papel em `log_usuario`.
- Funções: `fn_classificar_completude` (Baixa, Moderada, Alta), percentual de pretos e pardos por distrito, funções `SECURITY DEFINER` que reconferem no banco se quem pede é super admin ativo.
- Procedures: `sp_atualizar_atendimento` e `sp_planejar_capacitacao_com_cursor`.
- O último super admin ativo não pode ser removido.

## Papéis de banco (logins)
| Papel | Pode |
|---|---|
| `v2_owner` | Dono; roda migrações |
| `v2_leitura` | Só `SELECT` (usado pelo app e pela API) |
| `v2_importador` | Escreve só o que a importação precisa |

Papéis do app (`analista`, `admin`, `super_admin`) ficam em `app.usuario_papel` e são **outra coisa**: vêm do login Google.

## Onde está o código
| Caminho | O que faz |
|---|---|
| `src/db/migracoes/` | 19 migrações SQL numeradas (`NNN_nome.sql`; `.por_fonte.sql` roda em cada schema de fonte) |
| `src/db/migrar.py` | Aplica o que falta (idempotente) |
| `src/db/usuarios.py` | Linha de comando de usuários |
| `src/core/datasource.py`, `config.py` | Engine por fonte, fontes habilitadas |
| `src/core/papeis.py` | Papéis do app e o que cada um pode |
| `src/extract/` | Extratores das APIs públicas (CNES, IBGE, Dados Recife) e `lgpd.py` |
| `src/etl/` | `atualizar_api.py` (extrai, valida, registra, carrega), `carregar_api.py`, `catalogo.py` |
| `src/importer/` | Importação do PEC: contrato, validador, exemplo, serviço (lotes, trava, reversão) |
| `src/app/gestao_dados.py` | CRUD didático de 4 tabelas (só super admin, só no `mock`) |
| `data/bronze/` | Arquivos brutos extraídos, sem dado pessoal |

## Como rodar
```powershell
python -m src.db.migrar                       # cria/atualiza schemas e contrato
python -m src.etl.carregar_api                # data/bronze -> schemas api e pec
python -m src.etl.atualizar_api               # extrai de novo, valida e carrega
python -m src.core.frescor --verificar        # idade dos dados públicos (código 1 se defasado)
python -m src.mock_service.carregar_mock --cenario base --seed 2026
python -m src.db.usuarios listar              # também: adicionar, desativar (usa a conexão dona)
```

## Importação do PEC
Formato do CSV, colunas e erros possíveis: [FORMATO_IMPORTACAO_PEC.md](FORMATO_IMPORTACAO_PEC.md) (exemplo: [modelo_importacao_pec.csv](modelo_importacao_pec.csv)). Fluxo: enviar e validar > publicar ou descartar. Tudo entra ou nada muda; o mesmo arquivo não entra duas vezes; um lote publicado pode ser revertido (fica registrado).

## Atualização das fontes públicas
`atualizar_api` **valida antes de aceitar**: arquivo vazio, inválido ou com queda de mais de 10% de registros é rejeitado e o anterior continua valendo. O resultado fica em `app.fonte_atualizacao`. Limites de defasagem: CNES 45 dias; Censo e Dados Recife 365 dias.

## Testes
`tests/test_contrato_db.py`, `test_regras_db.py`, `test_usuarios.py`, `test_gestao_usuarios.py`, `test_gestao_dados.py`, `test_importador_*.py`, `test_api_lotes.py`, `test_atualizar_api.py`, `test_lgpd_bronze.py`, `test_papeis.py`. Os de banco exigem `NEON_DATABASE_URL` e rodam **um por vez**, porque criam e removem dados.

## Antes de mexer
- **Nunca edite uma migração já aplicada.** Crie a próxima. `016` e `017` convivem; não renumere.
- Não regere o mock de produção sem refazer os ajustes de idade (ver [inferência](../inferencia/README.md)).
- Se mudar uma view usada pela API ou pelo ML, rode os testes de contrato e de API.
- Novos campos pessoais exigem decisão de LGPD antes: o `pec` é sensível e a tela só mostra agregados.
- Neon gratuito: 10 branches e 1 GB. Apagar uma branch não afeta a produção (são cópias independentes).
