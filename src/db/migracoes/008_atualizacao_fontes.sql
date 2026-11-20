-- 008 - Registro das atualizacoes da fonte publica (api): uma linha por conjunto de dados e por execucao.
-- E a base do alerta de defasagem: a idade de cada conjunto e medida a partir da ultima execucao BEM-SUCEDIDA.

CREATE TABLE app.fonte_atualizacao (
    id_atualizacao bigserial PRIMARY KEY,
    dataset        text NOT NULL,
    executado_em   timestamptz NOT NULL DEFAULT now(),
    status         text NOT NULL CHECK (status IN ('ok', 'sem_mudanca', 'rejeitado', 'falhou', 'ignorado')),
    arquivo        text,
    registros      integer,
    hash_conteudo  text,
    mensagem       text,
    duracao_s      numeric
);
CREATE INDEX idx_fonte_atualizacao_dataset ON app.fonte_atualizacao (dataset, executado_em DESC);
COMMENT ON TABLE app.fonte_atualizacao IS
    'ok = dado novo aceito; sem_mudanca = verificado e identico ao anterior (conta como atualizado); '
    'rejeitado = baixado mas reprovado na validacao (nao entra); falhou = erro; ignorado = dependencia falhou.';

GRANT SELECT ON app.fonte_atualizacao TO v2_leitura, v2_importador;
