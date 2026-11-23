-- Uma linha por pessoa com os campos da ficha (orientacao, identidade de genero, deficiencia, raca/cor, microarea) e a hierarquia
-- microarea -> equipe -> UBS -> distrito. A visao JA EXISTE na producao (criada em 22/11/2026 fora do repositorio); por isso
-- CREATE OR REPLACE: no banco novo cria, na producao nao muda nada e a migracao so passa a constar como aplicada.
-- Nenhum dado identificavel: so id interno, datas e categorias. Lotes de importacao revertidos ficam de fora (l.ativo).
CREATE OR REPLACE VIEW v_pessoa_ficha AS
SELECT p.id_pessoa,
       CASE WHEN p.deseja_informar_orientacao_sexual THEN 'Sim'
            WHEN NOT p.deseja_informar_orientacao_sexual THEN 'Não' END AS deseja_informar_orientacao_sexual,
       os.descricao AS orientacao_sexual,
       CASE WHEN p.deseja_informar_identidade_genero THEN 'Sim'
            WHEN NOT p.deseja_informar_identidade_genero THEN 'Não' END AS deseja_informar_identidade_genero,
       ig.descricao AS identidade_genero,
       p.nome_social,
       CASE WHEN p.tem_deficiencia THEN 'Sim'
            WHEN NOT p.tem_deficiencia THEN 'Não' END AS tem_deficiencia,
       (SELECT string_agg(d.descricao, '; ' ORDER BY d.descricao)
          FROM pessoa_deficiencia pd JOIN deficiencia d USING (id_deficiencia)
         WHERE pd.id_pessoa = p.id_pessoa) AS deficiencia_tipo,
       rc.descricao AS raca_cor,
       p.data_nascimento,
       p.data_coleta,
       date_part('year', age(p.data_coleta, p.data_nascimento))::integer AS idade_na_coleta,
       m.codigo AS microarea,
       p.id_equipe AS codigo_equipe,
       e.nome_equipe,
       u.cnes AS cnes_ubs,
       u.nome_fantasia AS ubs,
       u.distrito_sanitario_codigo,
       ds.nome AS distrito_sanitario
FROM pessoa p
LEFT JOIN import_lote l ON l.id_lote = p.id_lote
LEFT JOIN microarea m ON m.id_microarea = p.id_microarea
LEFT JOIN equipe_saude e ON e.codigo_equipe = p.id_equipe
LEFT JOIN unidade_saude u ON u.cnes = e.cnes_unidade
LEFT JOIN distrito_sanitario ds ON ds.codigo = u.distrito_sanitario_codigo
LEFT JOIN raca_cor rc ON rc.id_raca_cor = p.id_raca_cor
LEFT JOIN orientacao_sexual os ON os.id_orientacao_sexual = p.id_orientacao_sexual
LEFT JOIN identidade_genero ig ON ig.id_identidade_genero = p.id_identidade_genero
WHERE p.id_lote IS NULL OR l.ativo;

COMMENT ON VIEW v_pessoa_ficha IS
    'Uma linha por pessoa com os campos da ficha: orientação e identidade de gênero ("Não" = categoria vazia), deficiência, raça/cor, microárea e equipe, com UBS e distrito sanitário pela hierarquia microárea, equipe, UBS e distrito.';
GRANT SELECT ON v_pessoa_ficha TO v2_leitura, v2_importador;
