-- =====================================================================
-- Projeto Equidade em Saúde no Recife
-- 04 · Microáreas: teste qui-quadrado de independência com p-valor por
--      permutação (seção 5.3 do relatório)
--
-- Roda na branch ajuste-proporcoes-aula9, depois do script 02.
-- Só lê dados: não altera nada.
--
-- Por que permutação: são ~33 pessoas por microárea, então quase todos os
-- valores esperados da tabela microárea × categoria ficam abaixo de 5 e a
-- aproximação pela distribuição qui-quadrado não vale. Em vez dela:
--   1. calcula o χ² observado;
--   2. embaralha as categorias entre as pessoas 999 vezes (mantendo o
--      tamanho de cada microárea e o total de cada categoria) e calcula o
--      χ² de cada embaralhamento;
--   3. p-valor = (1 + nº de embaralhamentos com χ² >= observado) / (1 + 999).
-- O embaralhamento usa md5(id:perm:b) como semente, então o resultado é
-- sempre o mesmo.
--
-- χ² = Σ O² / E − n, com E = (total da microárea × total da categoria) / n.
--
-- Cada consulta leva de 1 a 3 minutos no Neon. Rode uma de cada vez.
-- Resultados no relatório: gênero p = 0,545; orientação p = 0,400;
-- raça/cor p = 0,586; deficiência p = 0,203.
-- =====================================================================

-- ---------- 1. Identidade de gênero ----------
WITH base AS (
  SELECT id_pessoa AS id, id_microarea AS mi, id_identidade_genero::text AS cat
  FROM pessoa WHERE id_identidade_genero IS NOT NULL
),
n    AS (SELECT count(*)::float8 AS n, count(DISTINCT mi) AS microareas FROM base),
rm   AS (SELECT mi, count(*)::float8 AS r FROM base GROUP BY 1),          -- total por microárea
cm   AS (SELECT cat, count(*)::float8 AS c FROM base GROUP BY 1),         -- total por categoria
pos  AS (SELECT mi, row_number() OVER (ORDER BY id) AS rn FROM base),     -- "cadeiras" das microáreas
perm AS (
  SELECT 0 AS b, mi, cat FROM base                                        -- b = 0: dados reais
  UNION ALL
  SELECT b, p.mi, l.cat
  FROM generate_series(1, 999) b,
       LATERAL (SELECT cat, row_number() OVER (ORDER BY md5(id::text || ':perm:' || b)) AS rn FROM base) l
  JOIN pos p USING (rn)
),
obs  AS (SELECT b, mi, cat, count(*)::float8 AS o FROM perm GROUP BY 1, 2, 3),
stat AS (
  SELECT b, sum(o * o / (r * c / n.n)) - n.n AS x2
  FROM obs JOIN rm USING (mi) JOIN cm USING (cat), n
  GROUP BY b, n.n
)
SELECT 'Identidade de gênero' AS variavel, n.n::int AS n, n.microareas,
       round(s0.x2::numeric, 1) AS qui_quadrado,
       round((1 + count(*) FILTER (WHERE s.x2 >= s0.x2 - 1e-9)) / 1000.0, 3) AS p_valor_permutacao
FROM stat s0 JOIN stat s ON s.b > 0, n
WHERE s0.b = 0
GROUP BY n.n, n.microareas, s0.x2;

-- ---------- 2. Orientação sexual ----------
WITH base AS (
  SELECT id_pessoa AS id, id_microarea AS mi, id_orientacao_sexual::text AS cat
  FROM pessoa WHERE id_orientacao_sexual IS NOT NULL
),
n    AS (SELECT count(*)::float8 AS n, count(DISTINCT mi) AS microareas FROM base),
rm   AS (SELECT mi, count(*)::float8 AS r FROM base GROUP BY 1),          -- total por microárea
cm   AS (SELECT cat, count(*)::float8 AS c FROM base GROUP BY 1),         -- total por categoria
pos  AS (SELECT mi, row_number() OVER (ORDER BY id) AS rn FROM base),     -- "cadeiras" das microáreas
perm AS (
  SELECT 0 AS b, mi, cat FROM base                                        -- b = 0: dados reais
  UNION ALL
  SELECT b, p.mi, l.cat
  FROM generate_series(1, 999) b,
       LATERAL (SELECT cat, row_number() OVER (ORDER BY md5(id::text || ':perm:' || b)) AS rn FROM base) l
  JOIN pos p USING (rn)
),
obs  AS (SELECT b, mi, cat, count(*)::float8 AS o FROM perm GROUP BY 1, 2, 3),
stat AS (
  SELECT b, sum(o * o / (r * c / n.n)) - n.n AS x2
  FROM obs JOIN rm USING (mi) JOIN cm USING (cat), n
  GROUP BY b, n.n
)
SELECT 'Orientação sexual' AS variavel, n.n::int AS n, n.microareas,
       round(s0.x2::numeric, 1) AS qui_quadrado,
       round((1 + count(*) FILTER (WHERE s.x2 >= s0.x2 - 1e-9)) / 1000.0, 3) AS p_valor_permutacao
FROM stat s0 JOIN stat s ON s.b > 0, n
WHERE s0.b = 0
GROUP BY n.n, n.microareas, s0.x2;

-- ---------- 3. Raça/cor ----------
WITH base AS (
  SELECT id_pessoa AS id, id_microarea AS mi, id_raca_cor::text AS cat
  FROM pessoa WHERE id_raca_cor IS NOT NULL
),
n    AS (SELECT count(*)::float8 AS n, count(DISTINCT mi) AS microareas FROM base),
rm   AS (SELECT mi, count(*)::float8 AS r FROM base GROUP BY 1),          -- total por microárea
cm   AS (SELECT cat, count(*)::float8 AS c FROM base GROUP BY 1),         -- total por categoria
pos  AS (SELECT mi, row_number() OVER (ORDER BY id) AS rn FROM base),     -- "cadeiras" das microáreas
perm AS (
  SELECT 0 AS b, mi, cat FROM base                                        -- b = 0: dados reais
  UNION ALL
  SELECT b, p.mi, l.cat
  FROM generate_series(1, 999) b,
       LATERAL (SELECT cat, row_number() OVER (ORDER BY md5(id::text || ':perm:' || b)) AS rn FROM base) l
  JOIN pos p USING (rn)
),
obs  AS (SELECT b, mi, cat, count(*)::float8 AS o FROM perm GROUP BY 1, 2, 3),
stat AS (
  SELECT b, sum(o * o / (r * c / n.n)) - n.n AS x2
  FROM obs JOIN rm USING (mi) JOIN cm USING (cat), n
  GROUP BY b, n.n
)
SELECT 'Raça/cor' AS variavel, n.n::int AS n, n.microareas,
       round(s0.x2::numeric, 1) AS qui_quadrado,
       round((1 + count(*) FILTER (WHERE s.x2 >= s0.x2 - 1e-9)) / 1000.0, 3) AS p_valor_permutacao
FROM stat s0 JOIN stat s ON s.b > 0, n
WHERE s0.b = 0
GROUP BY n.n, n.microareas, s0.x2;

-- ---------- 4. Deficiência ----------
WITH base AS (
  SELECT p.id_pessoa AS id, p.id_microarea AS mi, coalesce(pd.id_deficiencia::text, 'nenhuma') AS cat
  FROM pessoa p LEFT JOIN pessoa_deficiencia pd USING (id_pessoa)
  WHERE p.tem_deficiencia IS NOT NULL
),
n    AS (SELECT count(*)::float8 AS n, count(DISTINCT mi) AS microareas FROM base),
rm   AS (SELECT mi, count(*)::float8 AS r FROM base GROUP BY 1),          -- total por microárea
cm   AS (SELECT cat, count(*)::float8 AS c FROM base GROUP BY 1),         -- total por categoria
pos  AS (SELECT mi, row_number() OVER (ORDER BY id) AS rn FROM base),     -- "cadeiras" das microáreas
perm AS (
  SELECT 0 AS b, mi, cat FROM base                                        -- b = 0: dados reais
  UNION ALL
  SELECT b, p.mi, l.cat
  FROM generate_series(1, 999) b,
       LATERAL (SELECT cat, row_number() OVER (ORDER BY md5(id::text || ':perm:' || b)) AS rn FROM base) l
  JOIN pos p USING (rn)
),
obs  AS (SELECT b, mi, cat, count(*)::float8 AS o FROM perm GROUP BY 1, 2, 3),
stat AS (
  SELECT b, sum(o * o / (r * c / n.n)) - n.n AS x2
  FROM obs JOIN rm USING (mi) JOIN cm USING (cat), n
  GROUP BY b, n.n
)
SELECT 'Deficiência' AS variavel, n.n::int AS n, n.microareas,
       round(s0.x2::numeric, 1) AS qui_quadrado,
       round((1 + count(*) FILTER (WHERE s.x2 >= s0.x2 - 1e-9)) / 1000.0, 3) AS p_valor_permutacao
FROM stat s0 JOIN stat s ON s.b > 0, n
WHERE s0.b = 0
GROUP BY n.n, n.microareas, s0.x2;

-- ---------- Checagens de estrutura (seção 5.3) ----------
SELECT
  (SELECT count(*) FROM microarea)                                              AS microareas,
  (SELECT count(DISTINCT id_equipe) FROM microarea)                             AS equipes,
  (SELECT count(*) FROM pessoa p JOIN microarea m USING (id_microarea)
    WHERE m.id_equipe <> p.id_equipe)                                           AS pessoa_fora_da_equipe,
  (SELECT count(*) FROM microarea m
    WHERE NOT EXISTS (SELECT 1 FROM pessoa p WHERE p.id_microarea = m.id_microarea)) AS microareas_vazias,
  (SELECT min(k) || ' a ' || max(k) || ' (média ' || round(avg(k), 1) || ')'
     FROM (SELECT count(*) k FROM pessoa GROUP BY id_microarea) x)              AS pessoas_por_microarea,
  (SELECT count(*) FROM mock_pec_atendimentos m
     JOIN equipes_saude e ON e.codigo_equipe = m.codigo_equipe
     JOIN unidades_saude u ON u.cnes = e.cnes_unidade
    WHERE u.distrito_sanitario_codigo IS DISTINCT FROM m.distrito_sanitario_codigo) AS distrito_divergente,
  (SELECT count(*) FROM pessoa p JOIN atendimento a USING (id_pessoa)
    WHERE extract(year FROM age(a.data_hora_atendimento::date, p.data_nascimento))::int <> a.idade_no_atendimento) AS idade_divergente;
