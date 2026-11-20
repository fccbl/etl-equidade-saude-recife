-- 007 - Resultados do ML (classificacao de equipes com risco de baixo preenchimento).
-- Global (schema app): cada execucao e rotulada com a fonte. Quem treina e o dono; o app so le.

CREATE TABLE app.ml_execucao (
    id_execucao       bigserial PRIMARY KEY,
    fonte             text NOT NULL CHECK (fonte IN ('api', 'mock', 'pec')),
    versao_modelo     text NOT NULL,
    treinado_em       timestamptz NOT NULL DEFAULT now(),
    sintetico         boolean NOT NULL,
    referencia        text,                  -- ex.: cenario e semente do mock usados no treino
    meses_treino      text[] NOT NULL,
    meses_teste       text[] NOT NULL,
    mes_previsto      text NOT NULL,         -- mes para o qual as probabilidades valem
    prevalencia_teste numeric,
    metricas          jsonb NOT NULL,
    importancias      jsonb NOT NULL,
    parametros        jsonb NOT NULL
);
COMMENT ON TABLE app.ml_execucao IS
    'Uma linha por treino. Em fonte sintetica demonstra a tecnica e o pipeline; nao e achado sobre o Recife.';

CREATE TABLE app.ml_predicao_equipe (
    id_execucao   bigint NOT NULL REFERENCES app.ml_execucao (id_execucao) ON DELETE CASCADE,
    codigo_equipe text   NOT NULL,
    probabilidade numeric NOT NULL CHECK (probabilidade BETWEEN 0 AND 1),
    posicao       integer NOT NULL,          -- 1 = maior risco
    risco_alto    boolean NOT NULL,          -- dentro da capacidade de atendimento definida no treino
    comp_ultimo   numeric,                   -- indice composto do ultimo mes observado (0 a 1)
    PRIMARY KEY (id_execucao, codigo_equipe)
);
CREATE INDEX idx_ml_execucao_fonte ON app.ml_execucao (fonte, id_execucao DESC);

GRANT SELECT ON app.ml_execucao, app.ml_predicao_equipe TO v2_leitura, v2_importador;
