-- Unidades de saude com coordenadas, para o mapa do app. So cadastro (CNES): nenhum dado de atendimento ou de pessoa.
CREATE VIEW v_unidades_mapa AS
SELECT u.cnes,
       COALESCE(u.nome_fantasia, u.nome_empresarial)                      AS unidade,
       u.bairro,
       u.distrito_sanitario_codigo,
       u.latitude,
       u.longitude,
       count(e.codigo_equipe) FILTER (WHERE left(e.tipo_equipe, 3) = 'ESF') AS equipes_esf
FROM unidade_saude u
LEFT JOIN equipe_saude e ON e.cnes_unidade = u.cnes AND e.data_desativacao IS NULL
WHERE u.latitude IS NOT NULL AND u.longitude IS NOT NULL
GROUP BY u.cnes, u.nome_fantasia, u.nome_empresarial, u.bairro, u.distrito_sanitario_codigo, u.latitude, u.longitude;
COMMENT ON VIEW v_unidades_mapa IS
    'Unidades com latitude e longitude (CNES) e numero de equipes ESF ativas. Usada pelo mapa de unidades do app.';
