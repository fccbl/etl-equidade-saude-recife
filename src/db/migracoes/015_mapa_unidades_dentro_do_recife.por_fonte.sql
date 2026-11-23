-- Corrige a v_unidades_mapa: coordenada fora do Recife (erro de cadastro do CNES, ex.: latitude de outro municipio) nao entra,
-- porque distorceria o mapa. Mesmas colunas da 014, so o filtro muda.
CREATE OR REPLACE VIEW v_unidades_mapa AS
SELECT u.cnes,
       COALESCE(u.nome_fantasia, u.nome_empresarial)                      AS unidade,
       u.bairro,
       u.distrito_sanitario_codigo,
       u.latitude,
       u.longitude,
       count(e.codigo_equipe) FILTER (WHERE left(e.tipo_equipe, 3) = 'ESF') AS equipes_esf
FROM unidade_saude u
LEFT JOIN equipe_saude e ON e.cnes_unidade = u.cnes AND e.data_desativacao IS NULL
WHERE u.latitude BETWEEN -8.20 AND -7.90 AND u.longitude BETWEEN -35.05 AND -34.80
GROUP BY u.cnes, u.nome_fantasia, u.nome_empresarial, u.bairro, u.distrito_sanitario_codigo, u.latitude, u.longitude;
COMMENT ON VIEW v_unidades_mapa IS
    'Unidades com coordenada valida dentro do Recife (CNES) e numero de equipes ESF ativas. Usada pelo mapa de unidades do app.';
