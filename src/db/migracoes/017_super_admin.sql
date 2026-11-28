-- 017: tres papeis. analista (consulta), admin (gerente: importa dados) e super_admin (tecnico: gestao de dados, usuarios, modo tecnico).
-- Quem hoje e admin vira super_admin, para ninguem perder acesso; o novo super_admin rebaixa quem for so gerente.
-- Sem o caractere de porcentagem neste arquivo (o executor trata como parametro).
ALTER TABLE app.usuario_papel DROP CONSTRAINT IF EXISTS usuario_papel_papel_check;
UPDATE app.usuario_papel SET papel = 'super_admin' WHERE papel = 'admin';
ALTER TABLE app.usuario_papel ADD CONSTRAINT usuario_papel_papel_check CHECK (papel IN ('analista', 'admin', 'super_admin'));

CREATE OR REPLACE FUNCTION app.fn_gerenciar_usuario(p_admin text, p_email text, p_papel text, p_ativo boolean DEFAULT true)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, app AS $$
DECLARE
    v_email text := lower(trim(p_email));
    v_papel_ant text;
    v_ativo_ant boolean;
    v_achou boolean;
    v_supers integer;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM app.usuario_papel WHERE lower(email) = lower(p_admin) AND ativo AND papel = 'super_admin') THEN
        RAISE EXCEPTION 'Somente super administradores ativos podem gerenciar usuarios' USING ERRCODE = '42501';
    END IF;
    IF v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' THEN
        RAISE EXCEPTION USING MESSAGE = 'E-mail invalido: ' || p_email, ERRCODE = '22023';
    END IF;
    IF p_papel NOT IN ('analista', 'admin', 'super_admin') THEN
        RAISE EXCEPTION USING MESSAGE = 'Papel invalido: ' || p_papel, ERRCODE = '22023';
    END IF;
    SELECT papel, ativo INTO v_papel_ant, v_ativo_ant FROM app.usuario_papel WHERE email = v_email;
    v_achou := FOUND;
    IF v_achou AND v_papel_ant = 'super_admin' AND v_ativo_ant AND (p_papel <> 'super_admin' OR NOT p_ativo) THEN
        SELECT count(*) INTO v_supers FROM app.usuario_papel WHERE papel = 'super_admin' AND ativo;
        IF v_supers <= 1 THEN
            RAISE EXCEPTION 'Nao e possivel remover o ultimo super administrador ativo' USING ERRCODE = '23514';
        END IF;
    END IF;
    INSERT INTO app.usuario_papel (email, papel, ativo) VALUES (v_email, p_papel, p_ativo)
        ON CONFLICT (email) DO UPDATE SET papel = EXCLUDED.papel, ativo = EXCLUDED.ativo;
    INSERT INTO app.log_usuario (admin_email, alvo_email, papel_anterior, ativo_anterior, papel_novo, ativo_novo)
        VALUES (lower(p_admin), v_email, v_papel_ant, v_ativo_ant, p_papel, p_ativo);
END $$;

-- A gestao de dados (schema mock) passa a exigir super_admin; o resto das funcoes gd_* chama esta.
CREATE OR REPLACE FUNCTION mock.gd_exigir_admin(p_admin text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM app.usuario_papel
                    WHERE lower(email) = lower(coalesce(p_admin, '')) AND ativo AND papel = 'super_admin') THEN
        RAISE EXCEPTION 'Somente super administradores ativos podem alterar os dados' USING ERRCODE = '42501';
    END IF;
END;
$$;
