# Roteiro 04: Banco de dados e Neon (≈ 10 min, 10 slides)

Público: professora (disciplina de Banco de Dados). O banco é o coração: app, API, ML e CI conversam com ele.

## Slide 1: Capa (0:30)
"Vamos ver como os dados são organizados, protegidos e integrados à aplicação. Todos os outros componentes conversam com o banco."

## Slide 2: Por que Postgres e Neon (1:30)
"Postgres porque o problema é relacional (território, equipe, pessoa, atendimento) e a disciplina pede views, funções, procedures e triggers. O SQL é escrito à mão, sem ORM; o SQLAlchemy só executa o texto. As regras valem para qualquer cliente que conecte.
Neon porque é Postgres serverless e gratuito: dorme quando ocioso, tem branches, que são cópias instantâneas a partir da produção, e permite logins separados por papel. O plano gratuito limita a 10 branches."

## Slide 3: Esquemas (2:30)
"Um esquema por fonte, com o mesmo contrato: `api` para dados públicos, `mock` para os dados estatísticos e `pec` para o dado real, sensível pela LGPD. Mesmas tabelas e views nos três. Trocar a fonte no app é trocar o search_path. O esquema `app` guarda o que é da aplicação: usuários e logs, lotes de importação, execuções de ML, chaves da API e metadados das fontes. Resultado: a aplicação não sabe se o dado é público, estatístico ou real."

## Slide 4: Modelo de dados (3:30)
"O território é uma cadeia: distrito sanitário, unidade, equipe, micro-área. A pessoa pertence a uma equipe e a uma micro-área, e o atendimento é a unidade de observação. Tabelas de domínio guardam raça/cor, deficiência (N para N com a pessoa), orientação e identidade de gênero, tipo de atendimento e de profissional. Tabelas de referência trazem o Censo. E há índices para os acessos mais comuns: atendimento por data e por equipe, pessoa por equipe e micro-área."

## Slide 5: Views (4:15)
"O app, a API e o ML só leem views. Se a tabela mudar, a view absorve. As `v_` servem telas e API: `v_atendimentos`, `v_equipes`, `v_pessoa_ficha`, `v_unidades_mapa`. As `vw_` vieram da Etapa 04: `vw_equidade_distrital` e `vw_completude_por_equipe`, base do KPI e do ML. Ler pela view é trocar de fonte sem mexer na tela."

## Slide 6: Regras no banco (5:15)
"Triggers: limpam orientação sexual e identidade de gênero de menores de 10 anos e fazem auditoria de pessoa, atendimento, unidade e equipe. Funções: classificam a completude em Baixa, Moderada ou Alta, calculam o percentual de pretos e pardos por distrito e gravam quem mudou o quê. Procedures: atualizar atendimento e planejar capacitação com cursor, respeitando as vagas por equipe. Tudo vale mesmo que alguém contorne a tela."

## Slide 7: Segurança (6:30)
"Cadeia de conferência: o app ou a API conecta com login dedicado; o papel de banco `v2_leitura` só lê e `v2_importador` escreve só o que a importação precisa; funções SECURITY DEFINER reconferem no banco se quem pede é super admin ativo antes de gravar, então até um cliente adulterado não passa; e `log_usuario` e `log_auditoria` guardam autor, antes e depois. Senhas e URLs ficam em segredos do Render e do GitHub. E o último super admin ativo não pode ser removido."

## Slide 8: Migrações (7:30)
"O banco evolui por 19 arquivos SQL numerados em `src/db/migracoes`. `python -m src.db.migrar` é idempotente: só aplica o que falta. Arquivos `.por_fonte` rodam em cada esquema. O CI migra o banco de teste antes dos testes. A numeração garante ordem e reprodutibilidade. Cuidado real: 016 e 017 convivem, e nunca se deve regerar o mock de produção sem refazer os ajustes de idade."

## Slide 9: Neon na prática (8:30)
"Branches: `production`, padrão, com cerca de 228 MB e o banco real do app; um backup de 22/11; `ci-testes`, cópia da produção para o CI; e as de experimento. As conexões ficam no Render (leitura e importador), no GitHub (a do CI) e no `.env` local, fora do git. Com o limite de 10 branches, para criar outra apaga-se uma."

## Slide 10: Caso real (10:00)
"O CI falhava: teste de validação com 5 fora da tolerância, limite 3. A causa era a branch de testes desatualizada, com dados e esquemas antigos. Mesmo com Reset from parent o problema persistiu. Apagamos e recriamos a branch a partir da produção e atualizamos o segredo. Resultado: CI verde, 344 testes passando e 2 pulados. Lições: o banco de teste nasce da produção, é migrado antes dos testes e nunca é a própria produção, porque os testes criam e removem dados."

## Perguntas prováveis
- **Por que sem ORM?** Para mostrar SQL, views, funções e triggers; o SQLAlchemy só executa o texto.
- **Por que três esquemas iguais?** Uma tela serve às três fontes; a fonte é uma escolha, não um código diferente.
- **Apagar uma branch do Neon afeta a produção?** Não; branches são cópias independentes.
- **LGPD?** O esquema `pec` é tratado como sensível; hoje só há dados estatísticos, e há regra no banco para menores de 10 anos.
