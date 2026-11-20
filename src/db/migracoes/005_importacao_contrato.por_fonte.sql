-- 005 - Importacao (por fonte): chaves externas, view que respeita o lote ativo e permissoes.
-- O contrato continua IDENTICO nas tres fontes; so `pec` recebe permissao de escrita do importador.

-- Chaves naturais pseudonimizadas vindas do arquivo (NUNCA CPF/CNS). Garantem idempotencia
-- e sao a ultima barreira contra o mesmo atendimento entrar em dois lotes.
ALTER TABLE pessoa      ADD COLUMN id_externo text;
ALTER TABLE atendimento ADD COLUMN id_externo text;
CREATE UNIQUE INDEX ux_pessoa_id_externo      ON pessoa (id_externo)      WHERE id_externo IS NOT NULL;
CREATE UNIQUE INDEX ux_atendimento_id_externo ON atendimento (id_externo) WHERE id_externo IS NOT NULL;
CREATE INDEX idx_atendimento_lote ON atendimento (id_lote);

-- v_atendimentos passa a ler SOMENTE atendimentos de lote ativo (ou sem lote: api e mock).
-- Mesmas colunas e ordem de antes, entao as visoes dependentes continuam validas.
CREATE OR REPLACE VIEW v_atendimentos AS
SELECT a.id_atendimento,
       a.id_equipe                                AS codigo_equipe,
       u.cnes                                     AS cnes_unidade,
       u.distrito_sanitario_codigo,
       a.data_hora_atendimento::date              AS data_atendimento,
       ta.descricao                               AS tipo_atendimento,
       tp.descricao                               AS profissional_tipo,
       a.turno_atendimento,
       a.idade_no_atendimento                     AS idade,
       rc.descricao                               AS raca_cor,
       CASE WHEN p.tem_deficiencia IS NULL THEN NULL
            WHEN NOT p.tem_deficiencia THEN 'Nenhuma'
            ELSE (SELECT string_agg(d.descricao, '; ' ORDER BY d.descricao)
                    FROM pessoa_deficiencia pd
                    JOIN deficiencia d USING (id_deficiencia)
                   WHERE pd.id_pessoa = p.id_pessoa)
       END                                        AS deficiencia_tipo,
       p.deseja_informar_orientacao_sexual,
       os.descricao                               AS orientacao_sexual,
       p.deseja_informar_identidade_genero,
       ig.descricao                               AS identidade_genero,
       p.nome_social
FROM atendimento a
JOIN pessoa p                    ON p.id_pessoa = a.id_pessoa
JOIN equipe_saude e              ON e.codigo_equipe = a.id_equipe
LEFT JOIN app.import_lote l      ON l.id_lote = a.id_lote
LEFT JOIN unidade_saude u        ON u.cnes = e.cnes_unidade
LEFT JOIN tipo_atendimento ta    ON ta.id_tipo_atendimento = a.id_tipo_atendimento
LEFT JOIN tipo_profissional tp   ON tp.id_tipo_profissional = a.id_tipo_profissional
LEFT JOIN raca_cor rc            ON rc.id_raca_cor = p.id_raca_cor
LEFT JOIN orientacao_sexual os   ON os.id_orientacao_sexual = p.id_orientacao_sexual
LEFT JOIN identidade_genero ig   ON ig.id_identidade_genero = p.id_identidade_genero
WHERE a.id_lote IS NULL OR l.ativo;

-- O trigger de auditoria precisa gravar em log_auditoria mesmo quando quem altera e o importador
-- (que nao le nem escreve nesse log). SECURITY DEFINER e seguro aqui: a funcao tem o
-- search_path fixado (SET ... FROM CURRENT) e so insere o registro do proprio disparo.
ALTER FUNCTION fn_auditar() SECURITY DEFINER;

-- Permissoes de escrita do importador: somente no schema pec.
DO $$
BEGIN
    IF current_schema() = 'pec' THEN
        GRANT INSERT ON pessoa, atendimento, pessoa_deficiencia, microarea TO v2_importador;
        GRANT USAGE ON SEQUENCE pessoa_id_pessoa_seq, atendimento_id_atendimento_seq,
                                microarea_id_microarea_seq TO v2_importador;
        -- territorio do pec e sincronizado a partir do schema api pelo importador
        GRANT INSERT ON distrito_sanitario, unidade_saude, equipe_saude TO v2_importador;
    END IF;
END $$;
