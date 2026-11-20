-- 001 - Fundacao: controle da aplicacao (schema app).
-- Os schemas api/mock/pec sao criados pelo migrador na migracao por fonte.

COMMENT ON SCHEMA app IS 'Controle da aplicacao v2: fontes, usuarios, lotes de importacao, ML.';

CREATE TABLE app.fonte_metadados (
    fonte              text PRIMARY KEY CHECK (fonte IN ('api', 'mock', 'pec')),
    rotulo             text NOT NULL,
    sintetico          boolean NOT NULL,
    extraido_em        timestamptz,          -- quando a fonte foi atualizada pela ultima vez
    referencia         text,                 -- competencia CNES, ano do Censo, versao do PEC...
    versao_parametros  text,                 -- mock: versao do pacote params/
    cenario            text,                 -- mock: cenario gerado
    semente            integer,              -- mock: semente usada
    atualizado_em      timestamptz NOT NULL DEFAULT now()
);
INSERT INTO app.fonte_metadados (fonte, rotulo, sintetico) VALUES
    ('api',  'Dados publicos (CNES, IBGE, Dados Recife)', false),
    ('mock', 'Simulacao (dados SINTETICOS)',              true),
    ('pec',  'PEC/e-SUS (importado)',                     false);

CREATE TABLE app.usuario_papel (
    email      text PRIMARY KEY,
    papel      text NOT NULL CHECK (papel IN ('analista', 'gerente')),
    ativo      boolean NOT NULL DEFAULT true,
    criado_em  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE app.import_lote (
    id_lote        bigserial PRIMARY KEY,
    hash_arquivo   text NOT NULL UNIQUE,      -- SHA-256: impede reenvio do mesmo arquivo
    nome_arquivo   text NOT NULL,
    usuario_email  text NOT NULL,
    status         text NOT NULL DEFAULT 'recebido'
                   CHECK (status IN ('recebido', 'validado', 'rejeitado', 'publicado', 'revertido')),
    ativo          boolean NOT NULL DEFAULT false,   -- o app le somente lotes ativos
    total_linhas   integer,
    erros          jsonb,
    criado_em      timestamptz NOT NULL DEFAULT now(),
    publicado_em   timestamptz
);

GRANT USAGE ON SCHEMA app TO v2_leitura, v2_importador;
GRANT SELECT ON app.fonte_metadados, app.usuario_papel, app.import_lote TO v2_leitura, v2_importador;
GRANT INSERT, UPDATE ON app.import_lote TO v2_importador;
GRANT USAGE ON SEQUENCE app.import_lote_id_lote_seq TO v2_importador;
