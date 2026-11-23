-- 011: chaves de acesso da API de leitura (/v1). Guarda so o hash SHA-256; a chave inteira aparece uma unica vez, na criacao.
CREATE TABLE app.api_chave (
    id_chave   bigserial PRIMARY KEY,
    nome       text NOT NULL,
    prefixo    text NOT NULL UNIQUE,
    hash       text NOT NULL,
    escopos    text[] NOT NULL DEFAULT ARRAY['leitura'],
    ativo      boolean NOT NULL DEFAULT true,
    criado_por text NOT NULL,
    criado_em  timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE app.api_chave IS 'Chaves da API /v1 (so o hash). Escopos: leitura.';
REVOKE ALL ON app.api_chave FROM PUBLIC;
GRANT SELECT ON app.api_chave TO v2_leitura, v2_importador;
GRANT INSERT, UPDATE ON app.api_chave TO v2_importador;
GRANT USAGE ON SEQUENCE app.api_chave_id_chave_seq TO v2_importador;
