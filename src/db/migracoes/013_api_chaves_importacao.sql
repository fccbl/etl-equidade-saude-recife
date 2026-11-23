-- 013: chaves com escopo de importacao. A chave 'importar' age em nome de UM administrador (usuario_email): o servico de
-- importacao continua conferindo no banco se esse usuario e admin ativo, entao desativar o admin neutraliza a chave.
ALTER TABLE app.api_chave ADD COLUMN usuario_email text;
ALTER TABLE app.api_chave ADD CONSTRAINT api_chave_importar_exige_usuario
    CHECK (NOT ('importar' = ANY (escopos)) OR usuario_email IS NOT NULL);
COMMENT ON COLUMN app.api_chave.usuario_email IS 'Administrador em nome de quem a chave importa dados (obrigatorio no escopo importar).';
