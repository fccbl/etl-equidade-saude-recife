-- 020: acesso de demonstracao, com usuario e senha, sem Google (para quem nao consegue usar o login institucional).
-- A conta tem validade, pode ser desativada a qualquer momento e so fica logada em um lugar por vez: um login novo
-- encerra a sessao anterior. O papel vem de app.usuario_papel, por um identificador interno no dominio reservado
-- .invalid (nunca e um e-mail real, entao ninguem entra com ele pelo Google), e passa pelas mesmas conferencias de
-- permissao dos demais usuarios.
-- Nenhum login da aplicacao le esta tabela: o app so chama as funcoes abaixo (SECURITY DEFINER). O hash da senha e o da
-- sessao nunca saem do banco. Sem o caractere de porcentagem neste arquivo (o executor trata como parametro).
CREATE TABLE app.acesso_demo (
    usuario        text PRIMARY KEY CHECK (usuario ~ '^[a-z0-9][a-z0-9._-]{2,39}$'),
    email_interno  text NOT NULL UNIQUE CHECK (email_interno = 'demo-' || usuario || '@equidados.invalid'),
    sal            text NOT NULL,
    senha_hash     text NOT NULL,                      -- PBKDF2-SHA256 calculado pelo app (src/core/acesso_demo.py)
    valido_ate     timestamptz NOT NULL,
    ativo          boolean NOT NULL DEFAULT true,
    sessao_hash    text,                               -- SHA-256 do token da sessao atual (uma so)
    sessao_em      timestamptz,
    falhas         integer NOT NULL DEFAULT 0,
    bloqueado_ate  timestamptz,
    criado_em      timestamptz NOT NULL DEFAULT now(),
    criado_por     text NOT NULL
);
COMMENT ON TABLE app.acesso_demo IS 'Contas de demonstracao (usuario e senha, sem Google), com validade e sessao unica. Sem leitura para os logins da aplicacao.';
REVOKE ALL ON app.acesso_demo FROM PUBLIC, v2_leitura, v2_importador;

-- Sal da conta, para o app calcular o hash da senha digitada. Para usuario inexistente devolve um sal fixo derivado
-- do nome, para a resposta nao revelar quais usuarios existem.
CREATE OR REPLACE FUNCTION app.fn_demo_sal(p_usuario text) RETURNS text
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, app AS $$
    SELECT coalesce((SELECT sal FROM app.acesso_demo WHERE usuario = lower(trim(p_usuario))),
                    md5('equidados-demo:' || lower(trim(coalesce(p_usuario, '')))));
$$;

-- Ha conta de demonstracao utilizavel agora? (a tela so mostra o formulario quando ha)
CREATE OR REPLACE FUNCTION app.fn_demo_disponivel() RETURNS boolean
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, app AS $$
    SELECT EXISTS (SELECT 1 FROM app.acesso_demo d JOIN app.usuario_papel u ON u.email = d.email_interno
                    WHERE d.ativo AND u.ativo AND d.valido_ate > now());
$$;

-- Confere usuario e hash da senha. Certo: abre uma sessao nova (a anterior deixa de valer) e devolve o token.
-- Errado, vencido, desativado ou bloqueado: devolve NULL. Cinco erros seguidos bloqueiam a conta por 1 minuto.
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
    IF d.senha_hash IS DISTINCT FROM p_senha_hash THEN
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

-- A sessao continua valida? Devolve o identificador interno (para buscar o papel) ou NULL: token trocado por um
-- login em outro lugar, conta desativada ou vencida.
CREATE OR REPLACE FUNCTION app.fn_demo_sessao(p_usuario text, p_token text) RETURNS text
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, app AS $$
    SELECT d.email_interno FROM app.acesso_demo d JOIN app.usuario_papel u ON u.email = d.email_interno
     WHERE d.usuario = lower(trim(p_usuario)) AND d.ativo AND u.ativo AND d.valido_ate > now()
       AND d.sessao_hash = encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
$$;

-- Sair: encerra a sessao, se o token for o atual.
CREATE OR REPLACE FUNCTION app.fn_demo_sair(p_usuario text, p_token text) RETURNS void
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, app AS $$
    UPDATE app.acesso_demo SET sessao_hash = NULL
     WHERE usuario = lower(trim(p_usuario))
       AND sessao_hash = encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
$$;

REVOKE ALL ON FUNCTION app.fn_demo_sal(text), app.fn_demo_disponivel(), app.fn_demo_entrar(text, text),
                       app.fn_demo_sessao(text, text), app.fn_demo_sair(text, text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION app.fn_demo_sal(text), app.fn_demo_disponivel(), app.fn_demo_entrar(text, text),
                          app.fn_demo_sessao(text, text), app.fn_demo_sair(text, text) TO v2_leitura, v2_importador;
-- Entrar e sair gravam (sessao e tentativas): o app chama essas duas pelo login do importador, como as demais gravacoes.
