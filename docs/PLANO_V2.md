> **Atualização (21/11/2026):** o agente de perguntas (Ollama) foi **removido da v2**: dependia de um modelo local que não roda em hospedagem comum e nenhuma outra parte do sistema precisa dele. As menções a "agente" neste plano são do desenho original. O código está no histórico do git (commit anterior a esta remoção).

# Plano do projeto v2 — EquiDados (Equidade em Saúde, Recife)

Documento de planejamento. Base: análise da v1 (código + Neon `production`, somente leitura), diretório `codigo_equidade_saude_recife` (scripts 01–04), PDFs da Etapa 04 (modelo, esquema, índices, visões, funções, procedimentos, triggers, consultas), aulas 9 e 10 de Inferência Estatística e as orientações do grupo.

> Não consultados (conectores não autorizados): Monday, Figma, Google Site, pasta do Drive. Os itens de identidade visual e de metas/indicadores oficiais dependem deles.

---

## 1. Objetivo e premissas

**Problema.** A extração por API pública entrega dados defasados e só de território/linha de base. Não há atendimentos. O PEC/e-SUS real ainda não foi liberado.

**Papel do mock.** Mostrar ao cliente, dentro de um parâmetro estatístico aceitável, que o dashboard, o agente e os relatórios funcionam *se* os dados existirem. Pela aula 9: a base sintética "testa sistemas, validações e painéis antes da coleta real" e "nunca serve para afirmar algo sobre a população".

**Premissas.**
1. **Três fontes selecionáveis:** `api` (público, atualizado), `mock` (simulado, parametrizável), `pec` (real, via importação).
2. **v2 totalmente apartada da v1** (pasta, repositório git e banco). A v1 não é alterada. Ela é entrega da disciplina e evidência do relatório.
3. **Mock = endpoint.** Passa pelo mesmo caminho do PEC real. Ao liberar o PEC, troca-se a origem, não o desenho.
4. **ML por simulação**, porque os dados reais estão defasados.
5. **Dois perfis:** analista (consulta) e administrador (consulta + importação).
6. **Rotulagem:** todo dado `mock` é identificado como SINTÉTICO na interface.

---

## 2. Inventário: o que existe e o que isso implica

| Origem | O que traz | Implicação na v2 |
|---|---|---|
| v1: código | ETL (CNES, IBGE, Dados Recife), mock com pesos fixos, dashboard Streamlit, agente Ollama | Reaproveitar extração e telas; trocar o gerador |
| v1: Neon `production` | 9 tabelas, 126 MB; mock **sem** o ajuste; sem views, funções, triggers, `turno_atendimento` | Referência. Não replicar o estado, replicar o *desenho* |
| Branch `ajuste-proporcoes-aula9` + scripts 01–04 | Mock ajustado ao Censo/PNS; modelo relacional (`pessoa`, `atendimento`, `microarea`); testes de validação | Base do cenário `base` e do painel de validação |
| PDFs Etapa 04 | Esquema, 5 índices, 2 visões, 2 funções, 2 procedimentos, 2 triggers, log de auditoria, plano de capacitação | Portar para a v2 como camada de regras, corrigida |
| Aula 9 | Modelo de probabilidades condicionais, hipóteses H1–H8, validação binomial/Wilson | Módulo único de parâmetros (`modelo_aula09`) |
| Aula 10 | Qui-quadrado; cuidados: esperado ≥ 5, significativo ≠ importante | Regras do painel de validação e do ML |
| Tabelas `orientacaosexual_sintetica` (1,49 M) e `respostas_sinteticas` (116 k) | Entregas das aulas; as notebooks da turma leem do Neon da v1 | Ficam **na v1**. Regeneráveis na v2 por semente |

---

## 3. Arquitetura

```
 CNES / IBGE / Dados Recife ──► extração (agendada) ──► schema api  ┐
 Serviço Mock (FastAPI, cenários) ► ETL (mesmo caminho do PEC) ► schema mock ├► camada DataSource ─► Streamlit (analista/administrador)
 Upload do administrador (CSV) ► staging ► validação ► publicação ► schema pec ┘        ├─ seletor de fonte + selo de data/"SINTÉTICO"
                                                                                  └─ agente (Ollama) · ML · relatórios
```

### 3.1 Banco (Neon, projeto novo da v2)
- **Um projeto, um database, quatro schemas:** `api`, `mock`, `pec` (mesmas tabelas, o *contrato*) e `app` (controle: usuários, lotes, ML, metadados).
- O app escolhe a fonte trocando o `search_path`; a fonte escolhida entra em toda chave de cache.
- **Papéis:** `app_reader` (SELECT), `app_importer` (INSERT em staging + EXECUTE da função de publicação), `v2_owner` (migrações). Segredos só em `st.secrets`/variáveis de ambiente.
- Alternativa avaliada: três databases. Descartada por exigir três conexões e impedir views entre fontes; revisitar se a cota exigir isolamento total.

### 3.2 Contrato de dados (igual nas três fontes)
Fundido do esquema da Etapa 04 com o modelo relacional do script 02:

- **Território:** `distrito_sanitario`, `unidade_saude`, `equipe_saude`, `microarea`.
- **Categorias (nomes da ficha do e-SUS):** `raca_cor`, `identidade_genero` (Homem/Mulher transgênero, Travesti, Não-Binário…), `orientacao_sexual`, `deficiencia`, `tipo_atendimento`, `tipo_profissional`.
- **Fatos:** `pessoa`, `pessoa_deficiencia`, `atendimento` (inclui `turno_atendimento`).
- **Referência:** `censo_raca_cor`, `censo_deficiencia` (mantém `e_total`), `ref_populacao_negra_distrito` (marcada simulada).
- **Integridade:** `CHECK` de idade (0–120), `CHECK` de percentual (0–1), FKs para distrito e categorias (lacuna que a Etapa 04 reconhece), `CHECK` de coerência "deseja informar = Sim ⇔ categoria preenchida".
- **Padrão de nomes:** adotar a nomenclatura da ficha e `deseja_informar_*`. A v1 mantém os nomes antigos; só a v1 tem `informa_*` (aula 9).
- **Views comuns** em cada schema: `v_atendimentos`, `v_equipes`, `v_referencia_censo`. O dashboard e o agente consultam só views, então não conhecem a fonte.
- **Fonte `api`:** não tem atendimentos. A aba de equidade mostra "sem dados de atendimento nesta fonte".

### 3.3 Camada de regras (portada da Etapa 04)
- Índices: `(data)`, `(distrito)`, `(equipe)`, `(equipe, data)`, `(data, distrito)`.
- Visões: `vw_equidade_distrital`, `vw_completude_por_equipe`, lendo as views comuns.
- Funções: `fn_classificar_completude` (faixas 50%/80%, ilustrativas) e `fn_percentual_preto_ou_pardo_distrito`.
- Procedimentos: `sp_atualizar_atendimento` e `sp_planejar_capacitacao_com_cursor` (+ `plano_capacitacao_equipes`), alimentado pela saída do ML.
- Triggers: auditoria (`log_atendimentos`, `dados_anteriores`/`dados_novos` em JSONB) e limpeza de orientação/gênero/nome social para `idade < 10`. Valem também para o dado importado.

### 3.4 Frescor dos dados
- Tabela `app.fonte_metadados` por fonte: data de extração, competência (CNES), ano de referência (Censo), versão dos parâmetros/cenário/semente.
- A interface sempre mostra o selo de data. Alerta quando a extração passar de N dias (valor a definir com o grupo).
- Extração agendada (GitHub Actions ou cron) para a fonte `api`, com carga idempotente.

---

## 4. Geração de dados (mock) como endpoint

### 4.1 Módulo único de parâmetros
Um pacote `params/` com as probabilidades como configuração versionada, derivado do código da aula 9 (`probs_genero`, `probs_orient`, `gerar_base`). Hoje há três implementações divergentes (pandas da aula, SQL do script 01, pesos fixos do gerador da v1). A v2 mantém **uma**.

Hipóteses nomeadas e parametrizáveis:

| Id | Hipótese | Valor |
|---|---|---|
| H1 | Recusa de gênero = recusa de orientação | 3,4% |
| H2 | Pessoas trans 50/50 homens/mulheres | — |
| H3 | Travesti = 1/3 das transfemininas | 1/3 |
| H4 | Gênero "Outro" | 0,1% |
| H5 | "Outra orientação" → assexual/pansexual/outro | 40/40/20 |
| H6 | Gays e bissexuais escalam igual no Recife | ×1,39 |
| H7 | Não-Binário e Outro: média dos perfis | — |
| H8 | Informar gênero e orientação são independentes | — |
| **H9 (nova)** | Proporções de adultos (PNS, 18+) aplicadas a quem tem ≥ 10 anos | a documentar |

Referências: PNS 2019, Censo 2022 (razão de sexo 84,9/100; raça/cor; deficiência por SIDRA tabela 10127), Spizzirri et al. 2021.

### 4.2 Serviço
- FastAPI: `GET /mock/v1/atendimentos?cenario=&seed=&desde=` e `GET /mock/v1/parametros`.
- Reprodutível: ordenação fixa por `ORDER BY`, semente no cabeçalho, versão do pacote de parâmetros na resposta.
- Âncora territorial: equipes ESF ativas do schema `api` (414 hoje).

### 4.3 Cenários
- `base`: proporções do Censo/PNS (cenário do relatório validado).
- `anomalia_d03`: anomalia de registro "Amarela" no Distrito 03, reinjetada *após* o sorteio (o script 01 a apagaria).
- `equipe_com_salto`: alta atípica de preenchimento em uma equipe.
- `baixa_adesao_acs`: multiplicador de preenchimento menor para ACS.
- Cenários de sensibilidade: variação de H1–H9.

### 4.4 Campos que faltam no gerador da v1
`turno_atendimento`, `microarea`, `data_nascimento`, `hora`, e efeitos latentes por equipe/unidade (ver seção 5).

### 4.5 Validação do mock
Painel e rotina automática (reuso do script 03):
- teste z/binomial por categoria, IC 95% de Wilson, qui-quadrado de aderência;
- critério de aceitação: referência ≥ 5% → diferença ≤ 1 p.p.; referência < 5% → p₀ dentro do IC;
- mostrar **diferença em p.p. junto do p-valor** (aula 10: significativo ≠ importante);
- verificar esperado ≥ 5 antes de usar o qui-quadrado; senão agrupar categorias.

---

## 5. Machine learning (classificação de equipes de baixa completude)

- **Unidade:** equipe × mês. **Rótulo:** `baixa_completude`, derivado do índice composto de completude (raça/cor, deficiência, orientação, gênero), usando as faixas da `fn_classificar_completude`.
- **Atenção à circularidade.** Se o gerador decide o preenchimento por uma taxa por equipe, o modelo só redescobre essa regra. Por isso o gerador ganha efeitos latentes (equipe, unidade, território), ruído e regimes diferentes por cenário. As correlações precisam ser modeladas e documentadas, porque a base "imita proporções, não pessoas" (aula 9).
- **Features:** % de ACS, volume, distrito, perfil etário, tendência dos últimos meses. Excluir variáveis que definem o próprio rótulo.
- **Rigor:** divisão de treino/teste por tempo (meses finais) e por distrito; baseline com regressão logística; comparação com gradient boosting; métrica principal: recall nas equipes de baixa completude; explicabilidade (permutação/SHAP).
- **Restrições estatísticas.** Taxas de categorias raras por equipe têm n muito pequeno (aula 9: 57,4% de chance de zero travestis em 500 respostas). Não usar essas taxas como feature nem exibir sem n mínimo e aviso.
- **Saída:** `app.ml_predicoes_equipe` (equipe, mês, probabilidade, versão do modelo, fonte, aviso de sintético) → alimenta `sp_planejar_capacitacao_com_cursor`.
- **Escopo declarado na tela:** demonstra a técnica e o pipeline; não é achado sobre o Recife. Reaplicável ao PEC real com retreino.

---

## 6. Importação de dados (administrador) e concorrência

**Perfis.** Analista: as telas do painel (somente leitura). Admin (gerente): o painel mais "Importar dados". Super Admin: tudo, mais o Modo técnico, a Gestão de dados e o cadastro de usuários. As páginas restritas são escondidas e **bloqueadas no servidor** para os demais (migração 017). Login via `st.login` (OIDC) + tabela `app.usuario_papel` com lista permitida.

**Fluxo por lote:**
1. **Registro:** linha em `app.import_lote` (hash SHA-256 do arquivo `UNIQUE`, usuário, status, data).
2. **Staging:** carga em `pec_staging` com `lote_id`.
3. **Validação:** schema, domínio das categorias, regra de idade, duplicatas pela chave natural, colunas proibidas. Relatório de erros ao administrador *antes* de publicar.
4. **Publicação:** uma transação com upsert idempotente (`ON CONFLICT`) e o lote vira `ativo`.

**Concorrência:**
- `pg_try_advisory_lock` no banco: um importador por vez, entre sessões e processos. Quem não obtém a trava vê "importação em andamento". A trava em `st.session_state` não resolve.
- Leitura consistente: o app lê só o lote `ativo`. Sem carga parcial; rollback = desativar o lote.
- Antes de cada importação grande: branch do Neon como ponto de restauração.
- Auditoria: triggers de log (Etapa 04) em JSONB.

**LGPD.** Orientação sexual e deficiência são dados pessoais sensíveis (LGPD art. 5º, II). O importador **rejeita** colunas de identificação (nome, CPF, CNS, endereço) e aceita só os campos do contrato. Base legal e acordo com a Secretaria precisam ser formalizados antes de dado real.

---

## 7. Ética e leitura correta dos indicadores

- "Não" (deseja informar = Não) é resposta válida, não erro (aula 9). Separar na interface **não perguntado (NULL)** de **recusou (Não)**.
- Ranking de equipes por **taxa de pergunta**, não por taxa de "Sim". Evitar pressão por completude sobre a pessoa atendida.
- Contagens absolutas por distrito são enviesadas pelo número de equipes. Usar **taxas** com n mínimo e IC.
- Painéis e arquivos de dado sintético: rótulo SINTÉTICO visível. Não publicar gráficos do mock como se fossem do Recife.
- O mapa de gap racial não deve usar o "esperado por distrito" fictício como se fosse oficial. Marcar como simulado ou substituir por referência real.

---

## 8. Aplicação, identidade visual e publicação

- **Fase A (Streamlit):** multipágina (`st.navigation`), tema em `.streamlit/config.toml` + CSS, seletor de fonte, perfis, abas: Contexto Estrutural (api), Equidade e Qualidade (mock/pec), Equipes em risco (ML), Qualidade do mock (validação), Metodologia, Importar (administrador), Agente.
- **Identidade:** tokens (cores, fontes, logo) extraídos do Google Site e do Figma. *Pendente de acesso.*
- **Deploy:** Streamlit Community Cloud (app privado, lista de e-mails) ou Cloud Run/Render; segredos em `st.secrets`; domínio próprio.
- **Fase B (opcional):** front React/Next sobre API FastAPI, se o cliente exigir "cara de sistema" além do tema.

---

## 9. Para a apresentação ao professor

- Pasta `validacao/` versionada na v2 com os scripts 01–04 (a pasta `docs/` é ignorada pelo `.gitignore`), mais o relatório de validação.
- Páginas "Qualidade do mock" e "Metodologia" no app, com os testes, as hipóteses H1–H9 e os scripts para download.
- Mapa de rastreabilidade: cada tabela/objeto → entrega da disciplina (Etapa 04, aula 9, aula 10).
- A v1 e a branch `ajuste-proporcoes-aula9` permanecem **congeladas** como evidência. Papel só de leitura para conferência.

---

## 10. Estrutura do repositório v2

```
equidade-saude-recife-v2/
├── params/                 # módulo único de parâmetros (aula 9), hipóteses H1–H9
├── src/
│   ├── core/               # datasource.py (registro api|mock|pec), config, segredos
│   ├── extract/            # CNES, IBGE, Dados Recife (agendado)
│   ├── mock_service/       # FastAPI, cenários, gerador
│   ├── etl/                # bronze → silver → schemas api/mock/pec
│   ├── importer/           # lotes, staging, validação, publicação, trava
│   ├── ml/                 # features, treino, avaliação, predições
│   ├── db/                 # migrações: contrato, views, funções, triggers, papéis
│   ├── app/                # Streamlit (páginas, tema, perfis)
│   └── agent/              # agente Ollama (SQL somente leitura via views)
├── validacao/              # scripts 01–04 + relatório (professor)
├── tests/                  # params, reprodutibilidade, regras, importação, concorrência
└── .github/workflows/      # CI + extração agendada
```

---

## 11. Fases, entregas e critérios de aceite

Tamanhos relativos: P (poucas horas), M (1–2 dias), G (vários dias).

| Fase | Entregas | Aceite | Tam. |
|---|---|---|---|
| **0. Fundação** | Projeto Neon v2; papéis; `.env` só da v2; `requirements` fixos; CI básico | App sobe com `app_reader`; nenhuma credencial no repositório | P |
| **1. Contrato e fontes** | Migrações (esquema, FKs, categorias), views comuns, `datasource.py`, seletor, `fonte_metadados` | Troca de fonte sem alterar consulta; selo de data visível | M |
| **2. Parâmetros e mock** | Pacote `params/` (H1–H9), serviço FastAPI, cenários, ETL do mock | Mesma semente = mesmo resultado; `base` com 0 categorias fora da tolerância | G |
| **3. Regras da Etapa 04** | Índices, visões, funções, procedimentos, triggers, log | Objetos criados; trigger `<10` limpa também o importado; consultas da Etapa 04 rodam | M |
| **4. Extração agendada (`api`)** | Jobs idempotentes, metadados de frescor, alerta de defasagem | Execução automática; tela mostra data de extração | M |
| **5. Dashboard corrigido** | "Travesti", taxas no lugar de contagens, NULL × "Não", n mínimo, mapa de gap sem esperado fictício | Nenhuma métrica por contagem absoluta entre distritos | M |
| **6. ML** | Gerador com efeitos latentes, pipeline treino/teste, página de equipes em risco, ligação ao plano de capacitação | Métricas em teste temporal/distrital, explicabilidade e aviso de escopo | G |
| **7. Importação e perfis** | Login, papéis, lotes, validação, trava, publicação, rollback | Dois uploads simultâneos: um conclui, o outro é recusado; nenhuma carga parcial visível | G |
| **8. Validação e metodologia** | Painel de qualidade do mock, `validacao/`, mapa de rastreabilidade | Números do relatório reproduzidos; página para o professor | M |
| **9. Online** | Tema com a identidade do site, domínio, deploy, segredos | Acesso restrito por e-mail; build reproduzível | M |

Dependências: 0 → 1 → (2, 3, 4 em paralelo) → 5 → 6; 7 depende de 1 e 3; 8 depende de 2; 9 por último.

---

## 12. Testes e qualidade

- `params`: cada distribuição soma 1; sem "gay" em perfil feminino nem "lésbica" em masculino.
- Reprodutibilidade: mesma semente e ordem ⇒ mesma base (`equals`).
- Regras: `Sim ⇔ preenchido`; nenhum menor de 10 com orientação/gênero.
- Validação estatística automatizada (z, Wilson, qui-quadrado) rodando em CI com tolerâncias.
- Importação: concorrência (duas sessões), idempotência (mesmo hash), rejeição de colunas proibidas, rollback.
- Segurança: `app_reader` não consegue escrever; agente só executa `SELECT` em views.

---

## 13. Riscos

| Risco | Mitigação |
|---|---|
| Mock circular com o ML | Efeitos latentes, ruído, teste temporal; texto de escopo na tela |
| Confundir sintético com real | Selo SINTÉTICO, metadados, painéis por fonte |
| Cota do Neon | Regenerar por semente em vez de copiar; monitorar tamanho |
| Dado real sensível (LGPD) | Rejeição de identificadores, papéis, acordo com a Secretaria |
| Divergência de nomes entre camadas | Contrato único; view de compatibilidade só na transição |
| Dependência de cargas manuais (tabelas sem script) | Todo objeto do banco nasce de migração versionada |
| Credenciais expostas | Rotacionar a senha da v1 (circulou em texto); só segredos |

---

## 14. Decisões pendentes (preciso do grupo)

1. **Perfis:** confirmar que só o administrador importa e o analista só consulta.
2. **Hospedagem:** Streamlit Community Cloud ou serviço próprio.
3. **Formato do arquivo do PEC:** layout de colunas fornecido pela Secretaria.
4. **Bronze:** manter MongoDB Atlas na v2 ou usar arquivos + JSONB no Neon (menos peças). Recomendação: arquivos + JSONB; Mongo opcional.
5. **Defasagem tolerada** da fonte `api` antes de alertar (N dias).
6. **Nomes de colunas:** confirmar `deseja_informar_*` como padrão.
7. **PNS 1,8% vs 1,2% + 0,7%:** confirmar com o professor o total LGB nacional usado no fator ×1,39.
8. **Acesso a Monday, Figma, Google Site e Drive** para conferir metas, indicadores e identidade visual.
9. **Criar o projeto Neon da v2** e informar a string de conexão (única ação bloqueante agora).
