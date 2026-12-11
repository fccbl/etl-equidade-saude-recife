-- 021: restricoes da conta de demonstracao (revisao de seguranca da 020).
-- 1. A conta de demonstracao nao cria nem altera contas, mesmo com papel super_admin: um super admin cadastrado por ela
--    continuaria valendo depois que a conta vencesse ou fosse desativada. A tela avisa (src/core/papeis.py e a pagina
--    Usuarios); o banco recusa de novo. Importar e gerenciar os dados continuam permitidos (a conta testa a importacao).
-- 2. Ela nao conta como super admin na protecao do ultimo super admin ativo.
-- 3. A tabela guarda o SHA-256 do PBKDF2 que o app envia, e nao o PBKDF2: quem lesse a tabela nao entraria mandando o
--    valor guardado.
-- 4. Abrir e encerrar sessao gravam: so o login do importador chama (o de leitura perde a permissao).
-- Sem o caractere de porcentagem neste arquivo (o executor trata como parametro).

CREATE OR REPLACE FUNCTION app.fn_e_conta_demo(p_email text) RETURNS boolean
LANGUAGE sql IMMUTABLE SET search_path = pg_catalog AS $$
    SELECT right(lower(trim(coalesce(p_email, ''))), 18) = '@equidados.invalid';
$$;

CREATE OR REPLACE FUNCTION app.fn_gerenciar_usuario(p_admin text, p_email text, p_papel text, p_ativo boolean DEFAULT true)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, app AS $$
DECLARE
    v_email text := lower(trim(p_email));
    v_papel_ant text;
    v_ativo_ant boolean;
    v_achou boolean;
    v_supers integer;
BEGIN
    IF app.fn_e_conta_demo(p_admin) THEN
        RAISE EXCEPTION 'A conta de demonstracao nao gerencia usuarios' USING ERRCODE = '42501';
    END IF;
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

-- Contas criadas pela 020 (so existem em bancos de teste): passam a guardar o SHA-256 do PBKDF2.
UPDATE app.acesso_demo SET senha_hash = encode(sha256(convert_to(senha_hash, 'UTF8')), 'hex');

CREATE OR REPLACE FUNCTION app.fn_demo_entrar(p_usuario text, p_senha_hash text) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, app AS $$
DECLARE
    d app.acesso_demo;
    v_token text;
BEGIN
    SELECT * INTO d FROM app.acesso_demo WHERE usuario = lower(trim(p_usuario)) FOR UPDATE;
    IF NOT FOUND OR (d.bloqueado_ate IS NOT NULL AND d.bloqueado_ate > now()) THEN
        RETURN NULL;
    END IF;
    IF d.senha_hash IS DISTINCT FROM encode(sha256(convert_to(coalesce(p_senha_hash, ''), 'UTF8')), 'hex') THEN
        IF d.falhas + 1 >= 5 THEN
            UPDATE app.acesso_demo SET falhas = 0, bloqueado_ate = now() + interval '1 minute' WHERE usuario = d.usuario;
        ELSE
            UPDATE app.acesso_demo SET falhas = d.falhas + 1 WHERE usuario = d.usuario;
        END IF;
        RETURN NULL;
    END IF;
    IF NOT d.ativo OR d.valido_ate <= now()
       OR NOT EXISTS (SELECT 1 FROM app.usuario_papel WHERE email = d.email_interno AND ativo) THEN
        RETURN NULL;
    END IF;
    v_token := replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '');
    UPDATE app.acesso_demo
       SET sessao_hash = encode(sha256(convert_to(v_token, 'UTF8')), 'hex'), sessao_em = now(), falhas = 0, bloqueado_ate = NULL
     WHERE usuario = d.usuario;
    RETURN v_token;
END $$;

REVOKE EXECUTE ON FUNCTION app.fn_demo_entrar(text, text), app.fn_demo_sair(text, text) FROM v2_leitura;
