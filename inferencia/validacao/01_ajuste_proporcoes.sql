-- =====================================================================
-- Projeto Equidade em Saúde no Recife
-- 01 · Ajuste das proporções da tabela mock_pec_atendimentos
--
-- Onde rodar: Neon, projeto equidade-saude-recife, numa branch criada a
-- partir da production (foi assim que nasceu a ajuste-proporcoes-aula9).
-- Rode tudo de uma vez, numa única transação (BEGIN ... COMMIT), porque a
-- função e as tabelas de probabilidade são temporárias.
--
-- O que muda: só o CONTEÚDO dos campos preenchidos de
--   deseja_informar_identidade_genero, identidade_genero, nome_social,
--   deseja_informar_orientacao_sexual, orientacao_sexual,
--   raca_cor e deficiencia_tipo.
-- Os campos vazios (NULL) continuam vazios: eles simulam o que não foi
-- coletado no atendimento.
--
-- Reprodutível: cada sorteio usa uma "semente" fixa por linha
-- (id_atendimento + nome do campo). Rodar de novo dá o mesmo resultado.
-- =====================================================================

BEGIN;

-- ---------------------------------------------------------------------
-- Número "aleatório" fixo entre 0 e 1 para cada linha e cada campo.
-- md5(id:campo) -> 8 primeiros dígitos hexadecimais -> inteiro de 32 bits
-- -> dividido por 2^32.
-- ---------------------------------------------------------------------
CREATE FUNCTION pg_temp.u(i int, tag text) RETURNS float8
LANGUAGE sql IMMUTABLE AS $$
  SELECT ('x' || substr(md5(i::text || ':' || tag), 1, 8))::bit(32)::bigint / 4294967296.0
$$;

-- ---------------------------------------------------------------------
-- Cada tabela prob_* tem uma linha por categoria, com a probabilidade p
-- e o intervalo acumulado [lo, hi). Sorteia-se u e escolhe-se a categoria
-- cujo intervalo contém u. A última categoria vai até 2 para não sobrar
-- nenhum u fora por arredondamento.
-- ---------------------------------------------------------------------

-- Identidade de gênero (material da aula 9)
--   trans 0,69% (Spizzirri et al., 2021), dividido 50/50 entre homens e
--   mulheres (H2); travesti = 1/3 das identidades transfemininas (H3);
--   não-binário 1,19%; outro 0,10%; o resto é cis.
--   Entre os cis, mulheres = 100 / (100 + 84,9): razão de sexo do Censo
--   2022 no Recife.
--   "perfil" decide de qual tabela de orientação a pessoa sorteia.
CREATE TEMP TABLE prob_genero ON COMMIT DROP AS
WITH c AS (
  SELECT 0.0069::float8 AS p_trans, 0.0119::float8 AS p_nb,
         0.0010::float8 AS p_outro, 100 / (100 + 84.9)::float8 AS p_mulher
), v AS (
  SELECT * FROM c, LATERAL (VALUES
    (1, 'Homem cisgênero',  'masc',  (1 - p_trans - p_nb - p_outro) * (1 - p_mulher)),
    (2, 'Mulher cisgênero', 'fem',   (1 - p_trans - p_nb - p_outro) * p_mulher),
    (3, 'Homem trans',      'masc',  p_trans / 2),
    (4, 'Mulher trans',     'fem',   p_trans / 2 * 2 / 3),
    (5, 'Travesti',         'fem',   p_trans / 2 / 3),
    (6, 'Não-binário',      'misto', p_nb),
    (7, 'Outro',            'misto', p_outro)
  ) t(ord, categoria, perfil, p)
)
SELECT ord, categoria, perfil, p,
       sum(p) OVER (ORDER BY ord) - p AS lo,
       CASE WHEN ord = 7 THEN 2 ELSE sum(p) OVER (ORDER BY ord) END AS hi
FROM v;

-- Orientação sexual, condicional ao perfil de gênero (material da aula 9)
--   PNS 2019 por sexo: homens gay 1,4% e bi 0,5%; mulheres lésbica 0,9% e
--   bi 0,8%. Escalado para o Recife: f = (2,5% / 1,8%) / 0,966, em que
--   0,966 é a parte que respondeu à pergunta (H5 a H7).
--   "Outra" (0,1%) dividida 40/40/20 entre assexual, pansexual e outro.
--   Perfil misto (não-binário e outro) = média dos perfis masc e fem.
--   Heterossexual = o que falta para 100% em cada perfil.
CREATE TEMP TABLE prob_orient ON COMMIT DROP AS
WITH c AS (
  SELECT (0.025 / 0.018) / 0.966 AS f, 0.966 AS ps
), m AS (
  SELECT * FROM c, LATERAL (VALUES
    ('masc', 1, 'Gay', 0.014 * f), ('masc', 2, 'Lésbica', 0), ('masc', 3, 'Bissexual', 0.005 * f),
    ('fem',  1, 'Gay', 0),         ('fem',  2, 'Lésbica', 0.009 * f), ('fem', 3, 'Bissexual', 0.008 * f)
  ) t(perfil, ord, categoria, p)
), b AS (
  SELECT perfil, ord, categoria, p FROM m
  UNION ALL
  SELECT 'misto', ord, categoria, avg(p) FROM m GROUP BY ord, categoria
), e AS (
  SELECT * FROM b
  UNION ALL
  SELECT pf, o, cat, pp
  FROM (SELECT DISTINCT perfil AS pf FROM b) x, c,
       LATERAL (VALUES (4, 'Assexual', 0.0004 / ps), (5, 'Pansexual', 0.0004 / ps), (6, 'Outro', 0.0002 / ps)) t(o, cat, pp)
), h AS (
  SELECT * FROM e
  UNION ALL
  SELECT perfil, 7, 'Heterossexual', 1 - sum(p) FROM e GROUP BY perfil
)
SELECT perfil, ord, categoria, p::float8 AS p,
       (sum(p) OVER (PARTITION BY perfil ORDER BY ord) - p)::float8 AS lo,
       CASE WHEN ord = 7 THEN 2 ELSE sum(p) OVER (PARTITION BY perfil ORDER BY ord) END::float8 AS hi
FROM h;

-- Raça/cor: proporções do Recife no Censo 2022 (tabela censo_raca_cor do
-- próprio banco), iguais para todos os distritos.
CREATE TEMP TABLE prob_raca ON COMMIT DROP AS
WITH v AS (
  SELECT row_number() OVER (ORDER BY raca_cor) AS ord, raca_cor AS categoria,
         populacao::float8 / sum(populacao) OVER () AS p
  FROM censo_raca_cor WHERE ano = 2022
)
SELECT ord, categoria, p,
       sum(p) OVER (ORDER BY ord) - p AS lo,
       CASE WHEN ord = (SELECT max(ord) FROM v) THEN 2 ELSE sum(p) OVER (ORDER BY ord) END AS hi
FROM v;

-- Deficiência: Censo 2022, SIDRA.
--   Tabela 10125: 122.531 pessoas com deficiência em 1.460.199 pessoas de
--   2 anos ou mais no Recife (8,39%).
--   Tabela 10133: contagem por tipo ("muita dificuldade" + "não consegue").
--   Como o formulário guarda um tipo só, os 8,39% são repartidos entre os
--   tipos na proporção dessas contagens.
CREATE TEMP TABLE prob_def ON COMMIT DROP AS
WITH c AS (
  SELECT 122531.0::float8 / 1460199.0 AS p_any,
         (71401 + 20525 + 45714 + 23859 + 23642)::float8 AS soma
), t(ord, categoria, n) AS (VALUES
  (1, 'Dificuldade permanente para enxergar, mesmo usando óculos ou lentes de contato', 71401),
  (2, 'Dificuldade permanente para ouvir, mesmo usando aparelhos auditivos', 20525),
  (3, 'Dificuldade permanente para andar ou subir degraus, mesmo usando prótese ou outro aparelho de auxílio', 45714),
  (4, 'Dificuldade permanente para pegar pequenos objetos, como botão ou lápis, ou abrir e fechar tampas de garrafas, mesmo usando aparelho de auxílio', 23859),
  (5, 'Dificuldade permanente para se comunicar, realizar cuidados pessoais, trabalhar ou estudar por causa de alguma limitação nas funções mentais', 23642)
), v AS (
  SELECT 0 AS ord, 'Nenhuma' AS categoria, 1 - p_any AS p FROM c
  UNION ALL
  SELECT t.ord, t.categoria, c.p_any * t.n / c.soma FROM t, c
)
SELECT ord, categoria, p,
       sum(p) OVER (ORDER BY ord) - p AS lo,
       CASE WHEN ord = 5 THEN 2 ELSE sum(p) OVER (ORDER BY ord) END AS hi
FROM v;

-- ---------------------------------------------------------------------
-- Sorteio. Para cada linha:
--   ig/io: "deseja informar?" -> "Não" com 3,4% (PNS 2019, H1);
--   g: categoria de gênero; o: orientação, dentro do perfil do gênero
--      sorteado (mesmo quando a pessoa não informou o gênero: o gênero é
--      sorteado só para escolher o perfil, sem ser gravado);
--   r: raça/cor; d: deficiência.
-- nome_social = 'Preenchido' só para homem trans, mulher trans e travesti.
-- ---------------------------------------------------------------------
UPDATE mock_pec_atendimentos m SET
  deseja_informar_identidade_genero = CASE WHEN m.deseja_informar_identidade_genero IS NULL THEN NULL
                                           WHEN x.ig < 0.034 THEN 'Não' ELSE 'Sim' END,
  identidade_genero = CASE WHEN m.deseja_informar_identidade_genero IS NOT NULL AND x.ig >= 0.034 THEN x.genero END,
  nome_social       = CASE WHEN m.deseja_informar_identidade_genero IS NOT NULL AND x.ig >= 0.034
                                AND x.genero IN ('Homem trans', 'Mulher trans', 'Travesti') THEN 'Preenchido' END,
  deseja_informar_orientacao_sexual = CASE WHEN m.deseja_informar_orientacao_sexual IS NULL THEN NULL
                                           WHEN x.io < 0.034 THEN 'Não' ELSE 'Sim' END,
  orientacao_sexual = CASE WHEN m.deseja_informar_orientacao_sexual IS NOT NULL AND x.io >= 0.034 THEN x.orientacao END,
  raca_cor          = CASE WHEN m.raca_cor IS NOT NULL THEN x.raca END,
  deficiencia_tipo  = CASE WHEN m.deficiencia_tipo IS NOT NULL THEN x.def END
FROM (
  SELECT a.id_atendimento AS id,
         pg_temp.u(a.id_atendimento, 'ig') AS ig,
         pg_temp.u(a.id_atendimento, 'io') AS io,
         g.categoria AS genero, o.categoria AS orientacao, r.categoria AS raca, d.categoria AS def
  FROM mock_pec_atendimentos a
  JOIN prob_genero g ON pg_temp.u(a.id_atendimento, 'g') >= g.lo AND pg_temp.u(a.id_atendimento, 'g') < g.hi
  JOIN prob_orient o ON o.perfil = g.perfil
                    AND pg_temp.u(a.id_atendimento, 'o') >= o.lo AND pg_temp.u(a.id_atendimento, 'o') < o.hi
  JOIN prob_raca   r ON pg_temp.u(a.id_atendimento, 'r') >= r.lo AND pg_temp.u(a.id_atendimento, 'r') < r.hi
  JOIN prob_def    d ON pg_temp.u(a.id_atendimento, 'd') >= d.lo AND pg_temp.u(a.id_atendimento, 'd') < d.hi
) x
WHERE x.id = m.id_atendimento;

-- ---------------------------------------------------------------------
-- Conferências (devem dar 0 nas duas últimas colunas)
-- ---------------------------------------------------------------------
SELECT count(*) AS linhas,
       count(deseja_informar_identidade_genero) AS genero_perguntado,
       count(deseja_informar_orientacao_sexual) AS orientacao_perguntada,
       count(raca_cor) AS com_raca,
       count(deficiencia_tipo) AS com_deficiencia,
       count(*) FILTER (WHERE identidade_genero = 'Mulher cisgênero' AND orientacao_sexual = 'Gay')
     + count(*) FILTER (WHERE identidade_genero = 'Homem cisgênero' AND orientacao_sexual = 'Lésbica') AS combinacoes_impossiveis,
       count(*) FILTER (WHERE (deseja_informar_identidade_genero = 'Sim') <> (identidade_genero IS NOT NULL))
     + count(*) FILTER (WHERE (deseja_informar_orientacao_sexual = 'Sim') <> (orientacao_sexual IS NOT NULL)) AS regra_sim_violada
FROM mock_pec_atendimentos;

COMMIT;

-- Correção de um erro de digitação na referência do banco (SIDRA 10133 dá 71.401):
-- UPDATE censo_deficiencia SET populacao = 71401
--  WHERE tipo_dificuldade LIKE 'Dificuldade permanente para enxergar%' AND populacao = 71402;
