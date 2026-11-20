-- 003 - Camada de regras (Etapa 04 portada para a v2): auditoria, triggers, funcoes,
-- visoes analiticas e procedimentos. Aplicada em cada schema de fonte (api, mock, pec).
--
-- Diferencas em relacao ao original da Etapa 04 (que lia mock_pec_atendimentos):
--  * le as views do contrato (v_atendimentos) e as tabelas normalizadas;
--  * regra de idade (< 10 anos) aplicada pela data de nascimento, em `pessoa`;
--  * "completude" de orientacao/genero = TAXA DE PERGUNTA (deseja informar preenchido, Sim ou Nao).
--    "Nao" e resposta valida (aula 9, slide 40) e nao conta como falta de preenchimento;
--  * nomes neutros quanto a fonte (a fonte pec nao e simulada); a referencia continua sinalizada.
-- Todo objeto fixa o search_path do schema em que foi criado (SET search_path FROM CURRENT).

-- ---------------------------------------------------------------------
-- Auditoria
-- ---------------------------------------------------------------------
CREATE TABLE log_auditoria (
    id_log           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tabela           text NOT NULL,
    operacao         text NOT NULL CHECK (operacao IN ('INSERT', 'UPDATE', 'DELETE')),
    id_registro      text NOT NULL,
    dados_anteriores jsonb,
    dados_novos      jsonb,
    usuario          text NOT NULL DEFAULT current_user,
    registrado_em    timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_log_auditoria_registro ON log_auditoria (tabela, id_registro);
COMMENT ON TABLE log_auditoria IS
    'Imagens anterior e posterior de cada linha alterada. Contem dados sensiveis: sem acesso de leitura para os papeis do app.';

CREATE FUNCTION fn_auditar() RETURNS trigger
LANGUAGE plpgsql
SET search_path FROM CURRENT
AS $$
DECLARE
    v_pk text := TG_ARGV[0];
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO log_auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos)
        VALUES (TG_TABLE_NAME, 'INSERT', to_jsonb(NEW) ->> v_pk, NULL, to_jsonb(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO log_auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos)
        VALUES (TG_TABLE_NAME, 'UPDATE', to_jsonb(NEW) ->> v_pk, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSE
        INSERT INTO log_auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos)
        VALUES (TG_TABLE_NAME, 'DELETE', to_jsonb(OLD) ->> v_pk, to_jsonb(OLD), NULL);
        RETURN OLD;
    END IF;
END;
$$;

-- ---------------------------------------------------------------------
-- Regra etaria: menores de 10 anos ficam fora da analise LGBTQIAPN+
-- (vale para qualquer origem: mock, API ou dado importado)
-- ---------------------------------------------------------------------
CREATE FUNCTION fn_limpar_dados_lgbtqiapn_menor_10() RETURNS trigger
LANGUAGE plpgsql
SET search_path FROM CURRENT
AS $$
DECLARE
    v_idade integer;
BEGIN
    IF NEW.data_nascimento IS NOT NULL THEN
        v_idade := date_part('year', age(COALESCE(NEW.data_coleta, CURRENT_DATE), NEW.data_nascimento))::integer;
        IF v_idade < 10 THEN
            NEW.deseja_informar_orientacao_sexual := NULL;
            NEW.id_orientacao_sexual := NULL;
            NEW.deseja_informar_identidade_genero := NULL;
            NEW.id_identidade_genero := NULL;
            NEW.nome_social := NULL;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_limpar_dados_lgbtqiapn_menor_10
BEFORE INSERT OR UPDATE ON pessoa
FOR EACH ROW EXECUTE FUNCTION fn_limpar_dados_lgbtqiapn_menor_10();
COMMENT ON TRIGGER trg_limpar_dados_lgbtqiapn_menor_10 ON pessoa IS
    'Limpa orientacao, identidade de genero e nome social de pessoas com menos de 10 anos (data de coleta - nascimento).';

CREATE TRIGGER trg_auditar_pessoa
AFTER INSERT OR UPDATE OR DELETE ON pessoa
FOR EACH ROW EXECUTE FUNCTION fn_auditar('id_pessoa');

CREATE TRIGGER trg_auditar_atendimento
AFTER INSERT OR UPDATE OR DELETE ON atendimento
FOR EACH ROW EXECUTE FUNCTION fn_auditar('id_atendimento');

-- ---------------------------------------------------------------------
-- Funcoes
-- ---------------------------------------------------------------------
CREATE FUNCTION fn_classificar_completude(p_completude_pct numeric) RETURNS text
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    IF p_completude_pct IS NULL THEN
        RETURN 'Sem dados';
    ELSIF p_completude_pct < 0 OR p_completude_pct > 100 THEN
        RAISE EXCEPTION 'Percentual de completude deve estar entre 0 e 100';
    ELSIF p_completude_pct < 50 THEN
        RETURN 'Baixa';
    ELSIF p_completude_pct < 80 THEN
        RETURN 'Moderada';
    ELSE
        RETURN 'Alta';
    END IF;
END;
$$;
COMMENT ON FUNCTION fn_classificar_completude(numeric) IS
    'Classifica a completude em Baixa (< 50), Moderada (< 80) ou Alta. Faixas ilustrativas para priorizacao, nao metas oficiais. Candidata a rotulo do classificador de ML.';

CREATE FUNCTION fn_percentual_preto_ou_pardo_distrito(p_distrito_sanitario_codigo text) RETURNS numeric
LANGUAGE sql
STABLE
SET search_path FROM CURRENT
AS $$
    SELECT ROUND(
        100.0 * COUNT(*) FILTER (WHERE raca_cor IN ('Preta', 'Parda')) / NULLIF(COUNT(raca_cor), 0),
        1)
    FROM v_atendimentos
    WHERE distrito_sanitario_codigo = p_distrito_sanitario_codigo
$$;
COMMENT ON FUNCTION fn_percentual_preto_ou_pardo_distrito(text) IS
    'Percentual de registros pretos ou pardos entre os atendimentos com raca/cor informada no distrito (NULL se nao houver dados).';

-- ---------------------------------------------------------------------
-- Visoes analiticas (agregados calculados ANTES dos JOINs, para nao multiplicar contagens)
-- ---------------------------------------------------------------------
CREATE VIEW vw_equidade_distrital AS
WITH distritos AS (
    SELECT codigo AS distrito_sanitario_codigo FROM distrito_sanitario
),
unidades AS (
    SELECT distrito_sanitario_codigo, COUNT(DISTINCT cnes) AS total_unidades
    FROM unidade_saude
    WHERE distrito_sanitario_codigo IS NOT NULL
    GROUP BY distrito_sanitario_codigo
),
equipes AS (
    SELECT u.distrito_sanitario_codigo, COUNT(DISTINCT e.codigo_equipe) AS total_equipes
    FROM equipe_saude e
    JOIN unidade_saude u ON u.cnes = e.cnes_unidade
    WHERE u.distrito_sanitario_codigo IS NOT NULL
    GROUP BY u.distrito_sanitario_codigo
),
atendimentos AS (
    SELECT distrito_sanitario_codigo,
           COUNT(*) AS total_atendimentos,
           COUNT(raca_cor) AS registros_com_raca_cor,
           COUNT(*) FILTER (WHERE raca_cor IN ('Preta', 'Parda')) AS registros_pretos_ou_pardos,
           COUNT(*) FILTER (WHERE idade >= 10) AS atendimentos_com_10_anos_ou_mais
    FROM v_atendimentos
    WHERE distrito_sanitario_codigo IS NOT NULL
    GROUP BY distrito_sanitario_codigo
),
atendimentos_recentes AS (
    SELECT distrito_sanitario_codigo, COUNT(*) AS atendimentos_ultimos_90_dias
    FROM v_atendimentos
    WHERE data_atendimento >= CURRENT_DATE - INTERVAL '90 days'
      AND data_atendimento < CURRENT_DATE + INTERVAL '1 day'
      AND distrito_sanitario_codigo IS NOT NULL
    GROUP BY distrito_sanitario_codigo
)
SELECT d.distrito_sanitario_codigo,
       COALESCE(u.total_unidades, 0) AS total_unidades,
       COALESCE(e.total_equipes, 0) AS total_equipes,
       COALESCE(a.total_atendimentos, 0) AS total_atendimentos,
       COALESCE(ar.atendimentos_ultimos_90_dias, 0) AS atendimentos_ultimos_90_dias,
       COALESCE(a.registros_com_raca_cor, 0) AS registros_com_raca_cor,
       ROUND(100.0 * COALESCE(a.registros_com_raca_cor, 0) / NULLIF(a.total_atendimentos, 0), 1)
           AS completude_raca_cor_pct,
       ROUND(100.0 * a.registros_pretos_ou_pardos / NULLIF(a.registros_com_raca_cor, 0), 1)
           AS percentual_preto_ou_pardo_observado,
       ROUND(100.0 * p.pct_esperado, 1) AS percentual_preto_ou_pardo_referencia,
       COALESCE(p.fonte_referencia = 'SIMULADO', false) AS referencia_simulada,
       ROUND(100.0 * p.pct_esperado
             - 100.0 * a.registros_pretos_ou_pardos / NULLIF(a.registros_com_raca_cor, 0), 1)
           AS diferenca_referencia_observado_pontos_percentuais,
       COALESCE(a.atendimentos_com_10_anos_ou_mais, 0) AS atendimentos_com_10_anos_ou_mais
FROM distritos d
LEFT JOIN unidades u ON u.distrito_sanitario_codigo = d.distrito_sanitario_codigo
LEFT JOIN equipes e ON e.distrito_sanitario_codigo = d.distrito_sanitario_codigo
LEFT JOIN atendimentos a ON a.distrito_sanitario_codigo = d.distrito_sanitario_codigo
LEFT JOIN atendimentos_recentes ar ON ar.distrito_sanitario_codigo = d.distrito_sanitario_codigo
LEFT JOIN ref_populacao_negra_distrito p ON p.distrito_sanitario_codigo = d.distrito_sanitario_codigo;
COMMENT ON VIEW vw_equidade_distrital IS
    'Por distrito: unidades, equipes, atendimentos, completude de raca/cor e comparacao com a referencia (sinalizada quando simulada).';

CREATE VIEW vw_completude_por_equipe AS
WITH atendimentos_equipe AS (
    SELECT codigo_equipe,
           COUNT(*) AS total_atendimentos,
           COUNT(raca_cor) AS registros_com_raca_cor,
           COUNT(deficiencia_tipo) AS registros_com_deficiencia,
           COUNT(*) FILTER (WHERE idade >= 10) AS atendimentos_com_10_anos_ou_mais,
           COUNT(deseja_informar_orientacao_sexual) FILTER (WHERE idade >= 10) AS perguntou_orientacao,
           COUNT(deseja_informar_identidade_genero) FILTER (WHERE idade >= 10) AS perguntou_identidade_genero,
           COUNT(orientacao_sexual) FILTER (WHERE idade >= 10) AS informou_orientacao,
           COUNT(identidade_genero) FILTER (WHERE idade >= 10) AS informou_identidade_genero,
           MAX(data_atendimento) AS data_ultimo_atendimento
    FROM v_atendimentos
    WHERE codigo_equipe IS NOT NULL
    GROUP BY codigo_equipe
)
SELECT e.codigo_equipe,
       e.nome_equipe,
       e.tipo_equipe,
       u.cnes AS cnes_unidade,
       COALESCE(u.nome_fantasia, u.nome_empresarial) AS unidade,
       u.distrito_sanitario_codigo,
       COALESCE(a.total_atendimentos, 0) AS total_atendimentos,
       a.data_ultimo_atendimento,
       ROUND(100.0 * a.registros_com_raca_cor / NULLIF(a.total_atendimentos, 0), 1) AS completude_raca_cor_pct,
       ROUND(100.0 * a.registros_com_deficiencia / NULLIF(a.total_atendimentos, 0), 1) AS completude_deficiencia_pct,
       -- taxa de PERGUNTA (Sim ou Nao): "Nao" e resposta valida, nao falta de preenchimento
       ROUND(100.0 * a.perguntou_orientacao / NULLIF(a.atendimentos_com_10_anos_ou_mais, 0), 1)
           AS taxa_pergunta_orientacao_10_mais_pct,
       ROUND(100.0 * a.perguntou_identidade_genero / NULLIF(a.atendimentos_com_10_anos_ou_mais, 0), 1)
           AS taxa_pergunta_identidade_genero_10_mais_pct,
       -- informativo: quem aceitou responder (nao usar para ranquear equipes)
       ROUND(100.0 * a.informou_orientacao / NULLIF(a.perguntou_orientacao, 0), 1)
           AS taxa_resposta_orientacao_entre_perguntados_pct,
       ROUND(100.0 * a.informou_identidade_genero / NULLIF(a.perguntou_identidade_genero, 0), 1)
           AS taxa_resposta_identidade_genero_entre_perguntados_pct,
       a.atendimentos_com_10_anos_ou_mais,
       ROUND(100.0 * p.pct_esperado, 1) AS percentual_negro_referencia_distrital,
       COALESCE(p.fonte_referencia = 'SIMULADO', false) AS referencia_simulada
FROM equipe_saude e
LEFT JOIN unidade_saude u ON u.cnes = e.cnes_unidade
LEFT JOIN atendimentos_equipe a ON a.codigo_equipe = e.codigo_equipe
LEFT JOIN ref_populacao_negra_distrito p ON p.distrito_sanitario_codigo = u.distrito_sanitario_codigo;
COMMENT ON VIEW vw_completude_por_equipe IS
    'Completude agregada por equipe, com unidade e distrito. Apoia priorizacao de apoio/capacitacao; nao avalia profissionais individualmente.';

-- ---------------------------------------------------------------------
-- Plano de capacitacao e procedimentos
-- ---------------------------------------------------------------------
CREATE TABLE plano_capacitacao_equipes (
    codigo_equipe             text PRIMARY KEY REFERENCES equipe_saude (codigo_equipe),
    distrito_sanitario_codigo text NOT NULL,
    completude_raca_cor_pct   numeric NOT NULL,
    sessoes_necessarias       integer NOT NULL,
    sessoes_alocadas          integer NOT NULL,
    status_alocacao           text NOT NULL CHECK (status_alocacao IN ('Alocado', 'Sem vagas suficientes')),
    gerado_em                 timestamptz NOT NULL DEFAULT now()
);

CREATE PROCEDURE sp_atualizar_atendimento(
    p_id_atendimento    bigint,
    p_data_atendimento  date,
    p_tipo_atendimento  text,
    p_turno_atendimento text,
    p_raca_cor          text,
    p_deficiencia       text
)
LANGUAGE plpgsql
SET search_path FROM CURRENT
AS $$
DECLARE
    v_pessoa bigint;
    v_tipo   smallint;
    v_raca   smallint;
    v_def    smallint;
BEGIN
    SELECT id_pessoa INTO v_pessoa FROM atendimento WHERE id_atendimento = p_id_atendimento;
    IF NOT FOUND THEN
        RAISE EXCEPTION USING MESSAGE = 'Atendimento ' || p_id_atendimento || ' nao encontrado';
    END IF;

    IF p_tipo_atendimento IS NOT NULL THEN
        SELECT id_tipo_atendimento INTO v_tipo FROM tipo_atendimento WHERE descricao = p_tipo_atendimento;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING MESSAGE = 'Tipo de atendimento invalido: ' || p_tipo_atendimento;
        END IF;
    END IF;
    IF p_raca_cor IS NOT NULL THEN
        SELECT id_raca_cor INTO v_raca FROM raca_cor WHERE descricao = p_raca_cor;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING MESSAGE = 'Raca/cor invalida: ' || p_raca_cor;
        END IF;
    END IF;
    IF p_deficiencia IS NOT NULL AND p_deficiencia <> 'Nenhuma' THEN
        SELECT id_deficiencia INTO v_def FROM deficiencia WHERE descricao = p_deficiencia;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING MESSAGE = 'Deficiencia invalida: ' || p_deficiencia;
        END IF;
    END IF;

    -- data nunca fica NULL (coluna obrigatoria): NULL mantem a data atual; nos demais campos NULL substitui
    UPDATE atendimento
       SET data_hora_atendimento = COALESCE(p_data_atendimento + data_hora_atendimento::time, data_hora_atendimento),
           id_tipo_atendimento = v_tipo,
           turno_atendimento = p_turno_atendimento
     WHERE id_atendimento = p_id_atendimento;

    UPDATE pessoa
       SET id_raca_cor = v_raca,
           tem_deficiencia = CASE WHEN p_deficiencia IS NULL THEN NULL ELSE p_deficiencia <> 'Nenhuma' END
     WHERE id_pessoa = v_pessoa;

    DELETE FROM pessoa_deficiencia WHERE id_pessoa = v_pessoa;
    IF v_def IS NOT NULL THEN
        INSERT INTO pessoa_deficiencia (id_pessoa, id_deficiencia) VALUES (v_pessoa, v_def);
    END IF;
END;
$$;
COMMENT ON PROCEDURE sp_atualizar_atendimento(bigint, date, text, text, text, text) IS
    'Atualiza data, tipo, turno, raca/cor e deficiencia (Nenhuma, categoria da ficha ou NULL) de um atendimento pelo ID. Data NULL mantem a atual; demais NULL substituem.';

CREATE PROCEDURE sp_planejar_capacitacao_com_cursor(p_vagas_por_distrito integer)
LANGUAGE plpgsql
SET search_path FROM CURRENT
AS $$
DECLARE
    c_equipes CURSOR FOR
        SELECT distrito_sanitario_codigo,
               codigo_equipe,
               completude_raca_cor_pct,
               GREATEST(1, CEIL((100 - completude_raca_cor_pct) / 20.0)::integer) AS sessoes_necessarias
        FROM vw_completude_por_equipe
        WHERE distrito_sanitario_codigo IS NOT NULL
          AND completude_raca_cor_pct IS NOT NULL
          AND completude_raca_cor_pct < 100
        ORDER BY distrito_sanitario_codigo, completude_raca_cor_pct, codigo_equipe;
    v_distrito text;
    v_equipe text;
    v_completude numeric;
    v_sessoes_necessarias integer;
    v_distrito_atual text := NULL;
    v_vagas_restantes integer := 0;
    v_sessoes_alocadas integer;
    v_status text;
BEGIN
    IF p_vagas_por_distrito IS NULL OR p_vagas_por_distrito < 0 THEN
        RAISE EXCEPTION 'O numero de vagas por distrito deve ser >= 0';
    END IF;
    DELETE FROM plano_capacitacao_equipes;
    OPEN c_equipes;
    LOOP
        FETCH c_equipes INTO v_distrito, v_equipe, v_completude, v_sessoes_necessarias;
        EXIT WHEN NOT FOUND;
        IF v_distrito IS DISTINCT FROM v_distrito_atual THEN
            v_distrito_atual := v_distrito;
            v_vagas_restantes := p_vagas_por_distrito;
        END IF;
        IF v_sessoes_necessarias <= v_vagas_restantes THEN
            v_sessoes_alocadas := v_sessoes_necessarias;
            v_vagas_restantes := v_vagas_restantes - v_sessoes_alocadas;
            v_status := 'Alocado';
        ELSE
            v_sessoes_alocadas := 0;
            v_status := 'Sem vagas suficientes';
        END IF;
        INSERT INTO plano_capacitacao_equipes (
            codigo_equipe, distrito_sanitario_codigo, completude_raca_cor_pct,
            sessoes_necessarias, sessoes_alocadas, status_alocacao)
        VALUES (v_equipe, v_distrito, v_completude, v_sessoes_necessarias, v_sessoes_alocadas, v_status);
    END LOOP;
    CLOSE c_equipes;
END;
$$;
COMMENT ON PROCEDURE sp_planejar_capacitacao_com_cursor(integer) IS
    'Substitui o plano e aloca pacotes inteiros de capacitacao por ordem de menor completude, respeitando as vagas por distrito. O encaixe depende do saldo deixado pelas equipes anteriores (decisao sequencial).';
