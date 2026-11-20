-- 004 - Importacao (parte global): staging e rastreabilidade dos lotes.

-- Linhas validadas aguardando publicacao. Guarda a linha crua (jsonb). E APAGADA apos a
-- publicacao ou o descarte: dado sensivel nao fica duplicado fora das tabelas finais.
CREATE TABLE app.import_staging (
    id_lote  bigint  NOT NULL REFERENCES app.import_lote (id_lote) ON DELETE CASCADE,
    linha    integer NOT NULL,                 -- numero da linha no arquivo (cabecalho = 1)
    dados    jsonb   NOT NULL,
    PRIMARY KEY (id_lote, linha)
);
COMMENT ON TABLE app.import_staging IS
    'Linhas validadas aguardando publicacao. Apagada apos publicar ou descartar o lote.';

ALTER TABLE app.import_lote
    ADD COLUMN publicado_por  text,
    ADD COLUMN revertido_em   timestamptz,
    ADD COLUMN revertido_por  text,
    ADD COLUMN total_avisos   integer NOT NULL DEFAULT 0;

-- O papel importador grava o staging e atualiza o lote; ninguem mais escreve.
GRANT SELECT, INSERT, DELETE ON app.import_staging TO v2_importador;
