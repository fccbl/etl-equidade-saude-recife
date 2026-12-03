-- 019 - KPI justo por equipe (resultado do ML, junto de cada execucao).
-- Global (schema app), como a 007: quem treina e o dono; o app so le. O resumo (coeficientes de contexto, comparacao de
-- rankings e validade preditiva) fica em app.ml_execucao.metricas (jsonb, chave "kpi"); aqui fica uma linha por equipe.

CREATE TABLE app.ml_kpi_equipe (
    id_execucao      bigint  NOT NULL REFERENCES app.ml_execucao (id_execucao) ON DELETE CASCADE,
    codigo_equipe    text    NOT NULL,
    atendimentos     integer NOT NULL,
    meses            integer NOT NULL,
    observado        numeric NOT NULL,
    esperado         numeric NOT NULL,
    kpi_ajustado     numeric NOT NULL,
    erro_padrao      numeric NOT NULL,
    ic_baixo         numeric NOT NULL,
    ic_alto          numeric NOT NULL,
    situacao         text    NOT NULL CHECK (situacao IN ('abaixo do esperado', 'dentro do esperado', 'acima do esperado')),
    posicao_bruta    integer NOT NULL,
    posicao_ajustada integer NOT NULL,
    PRIMARY KEY (id_execucao, codigo_equipe)
);
COMMENT ON TABLE app.ml_kpi_equipe IS
    'KPI justo: indice observado (0 a 1) comparado com o esperado para o contexto da equipe, com intervalo de 95 por cento. Em fonte sintetica demonstra a tecnica.';

GRANT SELECT ON app.ml_kpi_equipe TO v2_leitura, v2_importador;
