-- 009 - Populacao por bairro e por Distrito Sanitario (Censo 2022, IBGE: agregados por bairro).
-- O SIDRA nao tem nivel de bairro; o IBGE publica esses agregados em arquivo. O mapeamento bairro -> distrito
-- vem do Dados Recife (mesmos 94 bairros nos dois).

CREATE TABLE populacao_bairro (
    cd_bairro                 text PRIMARY KEY,
    nome_bairro               text NOT NULL,
    distrito_sanitario_codigo text NOT NULL REFERENCES distrito_sanitario (codigo),
    populacao                 integer NOT NULL,
    homens                    integer,
    mulheres                  integer,
    p_0_4 integer, p_5_9 integer, p_10_14 integer, p_15_19 integer, p_20_24 integer, p_25_29 integer,
    p_30_39 integer, p_40_49 integer, p_50_59 integer, p_60_69 integer, p_70_mais integer,
    branca integer, preta integer, amarela integer, parda integer, indigena integer,
    ano   integer NOT NULL DEFAULT 2022,
    fonte text    NOT NULL DEFAULT 'IBGE, Censo 2022, agregados por bairro'
);
CREATE INDEX idx_populacao_bairro_distrito ON populacao_bairro (distrito_sanitario_codigo);
COMMENT ON TABLE populacao_bairro IS
    'Censo 2022 por bairro. As faixas etarias sao de 5 anos: o 18+ exato nao existe aqui (ver v_populacao_distrito.adultos_18_aprox).';

CREATE VIEW v_populacao_distrito AS
SELECT distrito_sanitario_codigo,
       count(*)                                                                       AS bairros,
       sum(populacao)                                                                 AS populacao,
       sum(homens)                                                                    AS homens,
       sum(mulheres)                                                                  AS mulheres,
       sum(p_20_24 + p_25_29 + p_30_39 + p_40_49 + p_50_59 + p_60_69 + p_70_mais)     AS adultos_20_mais,
       sum(p_15_19)                                                                   AS p_15_19,
       -- APROXIMACAO documentada: as faixas sao de 5 anos, entao 18+ = 20+ mais 40 por cento (2 de 5 anos) da faixa 15-19
       round(sum(p_20_24 + p_25_29 + p_30_39 + p_40_49 + p_50_59 + p_60_69 + p_70_mais) + 0.4 * sum(p_15_19)) AS adultos_18_aprox,
       sum(preta + parda)                                                             AS pretos_pardos,
       sum(branca + preta + amarela + parda + indigena)                               AS com_cor_declarada,
       round(100.0 * sum(preta + parda) / nullif(sum(branca + preta + amarela + parda + indigena), 0), 1) AS pct_pretos_pardos
FROM populacao_bairro
GROUP BY distrito_sanitario_codigo;
COMMENT ON VIEW v_populacao_distrito IS
    'Populacao por Distrito Sanitario (soma dos bairros). pct_pretos_pardos usa como denominador quem declarou cor ou raca.';
