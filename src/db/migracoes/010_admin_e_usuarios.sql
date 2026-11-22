-- 010: o papel 'gerente' passa a se chamar 'admin' e o admin gerencia os usuarios pela propria aplicacao.
-- Nenhum login da aplicacao ganha escrita em app.usuario_papel: a escrita passa por uma funcao SECURITY DEFINER que
-- confere se quem pede e admin ativo, nao deixa o sistema sem administrador e registra tudo em app.log_usuario.
ALTER TABLE app.usuario_papel DROP CONSTRAINT IF EXISTS usuario_papel_papel_check;
UPDATE app.usuario_papel SET papel = 'admin' WHERE papel = 'gerente';
ALTER TABLE app.usuario_papel ADD CONSTRAINT usuario_papel_papel_check CHECK (papel IN ('analista', 'admin'));

CREATE TABLE app.log_usuario (
    id_log          bigserial PRIMARY KEY,
    em              timestamptz NOT NULL DEFAULT now(),
    admin_email     text NOT NULL,
    alvo_email      text NOT NULL,
    papel_anterior  text,
    ativo_anterior  boolean,
    papel_novo      text NOT NULL,
    ativo_novo      boolean NOT NULL
);
COMMENT ON TABLE app.log_usuario IS 'Quem cadastrou, promoveu ou desativou quem. Sem acesso para os logins da aplicacao.';

CREATE FUNCTION app.fn_gerenciar_usuario(p_admin text, p_email text, p_papel text, p_ativo boolean DEFAULT true)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, app AS $$
DECLARE
    v_email text := lower(trim(p_email));
    v_papel_ant text;
    v_ativo_ant boolean;
    v_achou boolean;
    v_admins integer;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM app.usuario_papel WHERE lower(email) = lower(p_admin) AND ativo AND papel = 'admin') THEN
        RAISE EXCEPTION 'Somente administradores ativos podem gerenciar usuarios' USING ERRCODE = '42501';
    END IF;
    IF v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' THEN
        RAISE EXCEPTION USING MESSAGE = 'E-mail invalido: ' || p_email, ERRCODE = '22023';
    END IF;
    IF p_papel NOT IN ('analista', 'admin') THEN
        RAISE EXCEPTION USING MESSAGE = 'Papel invalido: ' || p_papel, ERRCODE = '22023';
    END IF;
    SELECT papel, ativo INTO v_papel_ant, v_ativo_ant FROM app.usuario_papel WHERE email = v_email;
    v_achou := FOUND;
    IF v_achou AND v_papel_ant = 'admin' AND v_ativo_ant AND (p_papel <> 'admin' OR NOT p_ativo) THEN
        SELECT count(*) INTO v_admins FROM app.usuario_papel WHERE papel = 'admin' AND ativo;
        IF v_admins <= 1 THEN
            RAISE EXCEPTION 'Nao e possivel remover o ultimo administrador ativo' USING ERRCODE = '23514';
        END IF;
    END IF;
    INSERT INTO app.usuario_papel (email, papel, ativo) VALUES (v_email, p_papel, p_ativo)
        ON CONFLICT (email) DO UPDATE SET papel = EXCLUDED.papel, ativo = EXCLUDED.ativo;
    INSERT INTO app.log_usuario (admin_email, alvo_email, papel_anterior, ativo_anterior, papel_novo, ativo_novo)
        VALUES (lower(p_admin), v_email, v_papel_ant, v_ativo_ant, p_papel, p_ativo);
END $$;

REVOKE ALL ON FUNCTION app.fn_gerenciar_usuario(text, text, text, boolean) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION app.fn_gerenciar_usuario(text, text, text, boolean) TO v2_importador;
REVOKE ALL ON app.log_usuario FROM PUBLIC, v2_leitura, v2_importador;
