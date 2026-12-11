-- 022: a conta de demonstracao passa a ter acesso completo, inclusive cadastrar e alterar usuarios (decisao do
-- coordenador em 11/12/2026: o professor pediu acesso livre para a cliente). Recria app.fn_gerenciar_usuario sem a
-- recusa da 021. Continua valendo: a conta de demonstracao nao conta como super admin na protecao do ultimo super
-- admin ativo, e tudo o que ela fizer fica em app.log_usuario com o identificador interno dela
-- (demo-<usuario>@equidados.invalid), para revisar quando a demonstracao acabar.
-- Sem o caractere de porcentagem neste arquivo (o executor trata como parametro).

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
        SELECT count(*) INTO v_supers FROM app.usuario_papel
         WHERE papel = 'super_admin' AND ativo AND NOT app.fn_e_conta_demo(email);
        IF v_supers <= 1 AND NOT app.fn_e_conta_demo(v_email) THEN
            RAISE EXCEPTION 'Nao e possivel remover o ultimo super administrador ativo' USING ERRCODE = '23514';
        END IF;
    END IF;
    INSERT INTO app.usuario_papel (email, papel, ativo) VALUES (v_email, p_papel, p_ativo)
        ON CONFLICT (email) DO UPDATE SET papel = EXCLUDED.papel, ativo = EXCLUDED.ativo;
    INSERT INTO app.log_usuario (admin_email, alvo_email, papel_anterior, ativo_anterior, papel_novo, ativo_novo)
        VALUES (lower(p_admin), v_email, v_papel_ant, v_ativo_ant, p_papel, p_ativo);
END $$;
