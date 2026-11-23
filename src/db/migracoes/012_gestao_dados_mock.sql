-- 012: gestao de dados (Etapa 06): CRUD de 4 tabelas, execucao dos procedimentos e demonstracao dos triggers.
-- Tudo vive DENTRO do schema mock (dados sinteticos): DROP SCHEMA mock CASCADE remove estas funcoes junto.
-- Nenhum login da aplicacao ganha escrita direta: so EXECUTE nestas funcoes (SECURITY DEFINER), que reconferem
-- no banco se quem pede e admin ativo. Sem o caractere de porcentagem neste arquivo (o executor trata como parametro).

CREATE FUNCTION mock.gd_exigir_admin(p_admin text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM app.usuario_papel
                    WHERE lower(email) = lower(coalesce(p_admin, '')) AND ativo AND papel = 'admin') THEN
        RAISE EXCEPTION 'Somente administradores ativos podem alterar os dados' USING ERRCODE = '42501';
    END IF;
END;
$$;

-- ---------------------------------------------------------------- unidade_saude
CREATE FUNCTION mock.gd_salvar_unidade(p_admin text, p_criar boolean, p_cnes text, p_nome_fantasia text,
                                       p_bairro text, p_distrito text, p_tipo text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    IF coalesce(trim(p_cnes), '') = '' THEN RAISE EXCEPTION 'Informe o CNES da unidade'; END IF;
    IF p_distrito IS NOT NULL AND NOT EXISTS (SELECT 1 FROM mock.distrito_sanitario WHERE codigo = p_distrito) THEN
        RAISE EXCEPTION 'Distrito sanitario inexistente';
    END IF;
    IF p_criar THEN
        IF EXISTS (SELECT 1 FROM mock.unidade_saude WHERE cnes = trim(p_cnes)) THEN
            RAISE EXCEPTION 'Ja existe uma unidade com este CNES';
        END IF;
        INSERT INTO mock.unidade_saude (cnes, nome_fantasia, bairro, distrito_sanitario_codigo, tipo_estabelecimento)
        VALUES (trim(p_cnes), p_nome_fantasia, p_bairro, p_distrito, p_tipo);
    ELSE
        UPDATE mock.unidade_saude SET nome_fantasia = p_nome_fantasia, bairro = p_bairro,
               distrito_sanitario_codigo = p_distrito, tipo_estabelecimento = p_tipo
         WHERE cnes = p_cnes;
        IF NOT FOUND THEN RAISE EXCEPTION 'Unidade nao encontrada'; END IF;
    END IF;
END;
$$;

CREATE FUNCTION mock.gd_excluir_unidade(p_admin text, p_cnes text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    DELETE FROM mock.unidade_saude WHERE cnes = p_cnes;
    IF NOT FOUND THEN RAISE EXCEPTION 'Unidade nao encontrada'; END IF;
EXCEPTION WHEN foreign_key_violation THEN
    RAISE EXCEPTION 'A unidade possui equipes; exclua ou mova as equipes antes';
END;
$$;

-- ---------------------------------------------------------------- equipe_saude
CREATE FUNCTION mock.gd_salvar_equipe(p_admin text, p_criar boolean, p_codigo text, p_nome text, p_tipo text,
                                      p_cnes text, p_ativacao date, p_desativacao date) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    IF coalesce(trim(p_codigo), '') = '' THEN RAISE EXCEPTION 'Informe o codigo (INE) da equipe'; END IF;
    IF p_cnes IS NOT NULL AND NOT EXISTS (SELECT 1 FROM mock.unidade_saude WHERE cnes = p_cnes) THEN
        RAISE EXCEPTION 'Unidade (CNES) inexistente';
    END IF;
    IF p_desativacao IS NOT NULL AND p_ativacao IS NOT NULL AND p_desativacao < p_ativacao THEN
        RAISE EXCEPTION 'A desativacao nao pode ser anterior a ativacao';
    END IF;
    IF p_criar THEN
        IF EXISTS (SELECT 1 FROM mock.equipe_saude WHERE codigo_equipe = trim(p_codigo)) THEN
            RAISE EXCEPTION 'Ja existe uma equipe com este codigo';
        END IF;
        INSERT INTO mock.equipe_saude (codigo_equipe, nome_equipe, tipo_equipe, cnes_unidade, data_ativacao, data_desativacao)
        VALUES (trim(p_codigo), p_nome, p_tipo, p_cnes, p_ativacao, p_desativacao);
    ELSE
        UPDATE mock.equipe_saude SET nome_equipe = p_nome, tipo_equipe = p_tipo, cnes_unidade = p_cnes,
               data_ativacao = p_ativacao, data_desativacao = p_desativacao
         WHERE codigo_equipe = p_codigo;
        IF NOT FOUND THEN RAISE EXCEPTION 'Equipe nao encontrada'; END IF;
    END IF;
END;
$$;

CREATE FUNCTION mock.gd_excluir_equipe(p_admin text, p_codigo text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    DELETE FROM mock.equipe_saude WHERE codigo_equipe = p_codigo;
    IF NOT FOUND THEN RAISE EXCEPTION 'Equipe nao encontrada'; END IF;
EXCEPTION WHEN foreign_key_violation THEN
    RAISE EXCEPTION 'A equipe possui pessoas, atendimentos ou microareas; nao pode ser excluida';
END;
$$;

-- ---------------------------------------------------------------- pessoa (p_id nulo = criar)
CREATE FUNCTION mock.gd_salvar_pessoa(p_admin text, p_id bigint, p_equipe text, p_nascimento date, p_coleta date,
        p_raca text, p_tem_deficiencia boolean, p_quer_orientacao boolean, p_orientacao text,
        p_quer_genero boolean, p_genero text, p_nome_social text) RETURNS bigint
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
DECLARE
    v_raca smallint; v_ori smallint; v_gen smallint; v_id bigint;
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    IF NOT EXISTS (SELECT 1 FROM mock.equipe_saude WHERE codigo_equipe = p_equipe) THEN
        RAISE EXCEPTION 'Equipe inexistente';
    END IF;
    IF p_raca IS NOT NULL THEN
        SELECT id_raca_cor INTO v_raca FROM mock.raca_cor WHERE descricao = p_raca;
        IF NOT FOUND THEN RAISE EXCEPTION 'Raca/cor invalida'; END IF;
    END IF;
    IF p_orientacao IS NOT NULL THEN
        IF p_quer_orientacao IS NOT TRUE THEN RAISE EXCEPTION 'Para informar a orientacao, marque que a pessoa deseja informar'; END IF;
        SELECT id_orientacao_sexual INTO v_ori FROM mock.orientacao_sexual WHERE descricao = p_orientacao;
        IF NOT FOUND THEN RAISE EXCEPTION 'Orientacao sexual invalida'; END IF;
    END IF;
    IF p_genero IS NOT NULL THEN
        IF p_quer_genero IS NOT TRUE THEN RAISE EXCEPTION 'Para informar a identidade de genero, marque que a pessoa deseja informar'; END IF;
        SELECT id_identidade_genero INTO v_gen FROM mock.identidade_genero WHERE descricao = p_genero;
        IF NOT FOUND THEN RAISE EXCEPTION 'Identidade de genero invalida'; END IF;
    END IF;
    IF p_id IS NULL THEN
        INSERT INTO mock.pessoa (id_equipe, data_nascimento, data_coleta, id_raca_cor, tem_deficiencia,
                                 deseja_informar_orientacao_sexual, id_orientacao_sexual,
                                 deseja_informar_identidade_genero, id_identidade_genero, nome_social)
        VALUES (p_equipe, p_nascimento, p_coleta, v_raca, p_tem_deficiencia, p_quer_orientacao, v_ori,
                p_quer_genero, v_gen, p_nome_social)
        RETURNING id_pessoa INTO v_id;
    ELSE
        UPDATE mock.pessoa SET id_equipe = p_equipe, data_nascimento = p_nascimento, data_coleta = p_coleta,
               id_raca_cor = v_raca, tem_deficiencia = p_tem_deficiencia,
               deseja_informar_orientacao_sexual = p_quer_orientacao, id_orientacao_sexual = v_ori,
               deseja_informar_identidade_genero = p_quer_genero, id_identidade_genero = v_gen,
               nome_social = p_nome_social
         WHERE id_pessoa = p_id RETURNING id_pessoa INTO v_id;
        IF v_id IS NULL THEN RAISE EXCEPTION 'Pessoa nao encontrada'; END IF;
    END IF;
    RETURN v_id;
END;
$$;

CREATE FUNCTION mock.gd_excluir_pessoa(p_admin text, p_id bigint) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    DELETE FROM mock.pessoa_deficiencia WHERE id_pessoa = p_id;
    DELETE FROM mock.pessoa WHERE id_pessoa = p_id;
    IF NOT FOUND THEN RAISE EXCEPTION 'Pessoa nao encontrada'; END IF;
EXCEPTION WHEN foreign_key_violation THEN
    RAISE EXCEPTION 'A pessoa possui atendimentos; exclua os atendimentos antes';
END;
$$;

-- ---------------------------------------------------------------- atendimento (p_id nulo = criar)
CREATE FUNCTION mock.gd_salvar_atendimento(p_admin text, p_id bigint, p_pessoa bigint, p_equipe text,
        p_tipo text, p_profissional text, p_turno text, p_data_hora timestamp, p_idade integer) RETURNS bigint
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
DECLARE
    v_tipo smallint; v_prof smallint; v_id bigint;
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    IF NOT EXISTS (SELECT 1 FROM mock.pessoa WHERE id_pessoa = p_pessoa) THEN RAISE EXCEPTION 'Pessoa inexistente'; END IF;
    IF NOT EXISTS (SELECT 1 FROM mock.equipe_saude WHERE codigo_equipe = p_equipe) THEN RAISE EXCEPTION 'Equipe inexistente'; END IF;
    IF p_data_hora IS NULL THEN RAISE EXCEPTION 'Informe a data e hora do atendimento'; END IF;
    IF p_idade IS NOT NULL AND (p_idade < 0 OR p_idade > 120) THEN RAISE EXCEPTION 'Idade deve estar entre 0 e 120'; END IF;
    IF p_tipo IS NOT NULL THEN
        SELECT id_tipo_atendimento INTO v_tipo FROM mock.tipo_atendimento WHERE descricao = p_tipo;
        IF NOT FOUND THEN RAISE EXCEPTION 'Tipo de atendimento invalido'; END IF;
    END IF;
    IF p_profissional IS NOT NULL THEN
        SELECT id_tipo_profissional INTO v_prof FROM mock.tipo_profissional WHERE descricao = p_profissional;
        IF NOT FOUND THEN RAISE EXCEPTION 'Tipo de profissional invalido'; END IF;
    END IF;
    IF p_id IS NULL THEN
        INSERT INTO mock.atendimento (id_pessoa, id_equipe, id_tipo_atendimento, id_tipo_profissional,
                                      turno_atendimento, data_hora_atendimento, idade_no_atendimento)
        VALUES (p_pessoa, p_equipe, v_tipo, v_prof, p_turno, p_data_hora, p_idade) RETURNING id_atendimento INTO v_id;
    ELSE
        UPDATE mock.atendimento SET id_pessoa = p_pessoa, id_equipe = p_equipe, id_tipo_atendimento = v_tipo,
               id_tipo_profissional = v_prof, turno_atendimento = p_turno, data_hora_atendimento = p_data_hora,
               idade_no_atendimento = p_idade
         WHERE id_atendimento = p_id RETURNING id_atendimento INTO v_id;
        IF v_id IS NULL THEN RAISE EXCEPTION 'Atendimento nao encontrado'; END IF;
    END IF;
    RETURN v_id;
END;
$$;

CREATE FUNCTION mock.gd_excluir_atendimento(p_admin text, p_id bigint) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    DELETE FROM mock.atendimento WHERE id_atendimento = p_id;
    IF NOT FOUND THEN RAISE EXCEPTION 'Atendimento nao encontrado'; END IF;
END;
$$;

-- ---------------------------------------------------------------- procedimentos da Etapa 05
CREATE FUNCTION mock.gd_executar_atualizar_atendimento(p_admin text, p_id bigint, p_data date, p_tipo text,
        p_turno text, p_raca text, p_deficiencia text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    CALL mock.sp_atualizar_atendimento(p_id, p_data, p_tipo, p_turno, p_raca, p_deficiencia);
END;
$$;

CREATE FUNCTION mock.gd_executar_planejar_capacitacao(p_admin text, p_vagas integer) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    CALL mock.sp_planejar_capacitacao_com_cursor(p_vagas);
END;
$$;

-- ---------------------------------------------------------------- trigger de menores de 10 anos (demonstracao)
-- Grava uma pessoa de 5 anos COM orientacao, genero e nome social, devolve o que o trigger deixou gravado e remove a
-- pessoa (INSERT e DELETE ficam registrados em log_auditoria, o que demonstra o trigger de auditoria tambem).
CREATE FUNCTION mock.gd_demonstrar_trigger_menor_10(p_admin text) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
DECLARE
    v_equipe text; v_ori smallint; v_gen smallint; v_enviado jsonb; v_gravado jsonb; v_id bigint;
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    SELECT codigo_equipe INTO v_equipe FROM mock.equipe_saude ORDER BY codigo_equipe LIMIT 1;
    SELECT id_orientacao_sexual INTO v_ori FROM mock.orientacao_sexual ORDER BY 1 LIMIT 1;
    SELECT id_identidade_genero INTO v_gen FROM mock.identidade_genero ORDER BY 1 LIMIT 1;
    IF v_equipe IS NULL OR v_ori IS NULL OR v_gen IS NULL THEN RAISE EXCEPTION 'Sem equipe ou categorias para a demonstracao'; END IF;
    v_enviado := jsonb_build_object('data_nascimento', current_date - 1826, 'data_coleta', current_date,
        'deseja_informar_orientacao_sexual', true, 'id_orientacao_sexual', v_ori,
        'deseja_informar_identidade_genero', true, 'id_identidade_genero', v_gen, 'nome_social', 'Nome Social de Teste');
    INSERT INTO mock.pessoa (id_equipe, data_nascimento, data_coleta, deseja_informar_orientacao_sexual, id_orientacao_sexual,
                             deseja_informar_identidade_genero, id_identidade_genero, nome_social)
    VALUES (v_equipe, current_date - 1826, current_date, true, v_ori, true, v_gen, 'Nome Social de Teste')
    RETURNING id_pessoa INTO v_id;
    SELECT jsonb_build_object('data_nascimento', data_nascimento, 'data_coleta', data_coleta,
        'deseja_informar_orientacao_sexual', deseja_informar_orientacao_sexual, 'id_orientacao_sexual', id_orientacao_sexual,
        'deseja_informar_identidade_genero', deseja_informar_identidade_genero, 'id_identidade_genero', id_identidade_genero,
        'nome_social', nome_social)
      INTO v_gravado FROM mock.pessoa WHERE id_pessoa = v_id;
    DELETE FROM mock.pessoa WHERE id_pessoa = v_id;
    RETURN jsonb_build_object('enviado', v_enviado, 'gravado', v_gravado, 'id_pessoa_teste', v_id);
END;
$$;

-- ---------------------------------------------------------------- auditoria (log_auditoria nao e legivel pelos logins do app)
CREATE TRIGGER trg_auditar_unidade AFTER INSERT OR UPDATE OR DELETE ON mock.unidade_saude
FOR EACH ROW EXECUTE FUNCTION mock.fn_auditar('cnes');
CREATE TRIGGER trg_auditar_equipe AFTER INSERT OR UPDATE OR DELETE ON mock.equipe_saude
FOR EACH ROW EXECUTE FUNCTION mock.fn_auditar('codigo_equipe');

CREATE FUNCTION mock.gd_ler_auditoria(p_admin text, p_tabela text DEFAULT NULL, p_limite integer DEFAULT 50)
RETURNS TABLE (id_log bigint, tabela text, operacao text, id_registro text, dados_anteriores jsonb,
               dados_novos jsonb, registrado_em timestamptz)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, mock, app AS $$
BEGIN
    PERFORM mock.gd_exigir_admin(p_admin);
    RETURN QUERY
    SELECT l.id_log, l.tabela, l.operacao, l.id_registro, l.dados_anteriores, l.dados_novos, l.registrado_em
      FROM mock.log_auditoria l
     WHERE p_tabela IS NULL OR l.tabela = p_tabela
     ORDER BY l.id_log DESC LIMIT least(greatest(coalesce(p_limite, 50), 1), 500);
END;
$$;

-- So o login importador executa; ninguem mais (nem PUBLIC).
DO $$
DECLARE r record;
BEGIN
    FOR r IN SELECT oid FROM pg_proc WHERE pronamespace = 'mock'::regnamespace AND left(proname, 3) = 'gd_' LOOP
        EXECUTE 'REVOKE ALL ON FUNCTION ' || r.oid::regprocedure || ' FROM PUBLIC';
        EXECUTE 'GRANT EXECUTE ON FUNCTION ' || r.oid::regprocedure || ' TO v2_importador';
    END LOOP;
END $$;
