-- 002 - Contrato de dados (igual em api, mock e pec).
-- Fusao do esquema da Etapa 04 com o modelo relacional (pessoa/atendimento/microarea).
-- Nomes das categorias seguem a ficha de Cadastro Individual do e-SUS AB.

-- ---------- Territorio ----------
CREATE TABLE distrito_sanitario (
    codigo text PRIMARY KEY,
    nome   text
);

CREATE TABLE unidade_saude (
    cnes                      text PRIMARY KEY,
    nome_fantasia             text,
    nome_empresarial          text,
    bairro                    text,
    distrito_sanitario_codigo text REFERENCES distrito_sanitario (codigo),
    endereco                  text,
    cep                       text,
    latitude                  double precision,
    longitude                 double precision,
    tipo_estabelecimento      text
);

CREATE TABLE equipe_saude (
    codigo_equipe    text PRIMARY KEY,
    nome_equipe      text,
    tipo_equipe      text,
    cnes_unidade     text REFERENCES unidade_saude (cnes),
    data_ativacao    date,
    data_desativacao date
);

CREATE TABLE microarea (
    id_microarea serial PRIMARY KEY,
    codigo       text NOT NULL,
    id_equipe    text NOT NULL REFERENCES equipe_saude (codigo_equipe),
    UNIQUE (id_equipe, codigo)
);

-- ---------- Categorias (ids da ficha do e-SUS) ----------
CREATE TABLE raca_cor (id_raca_cor smallint PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO raca_cor VALUES (1,'Amarela'),(2,'Branca'),(3,'Indígena'),(4,'Parda'),(5,'Preta');

CREATE TABLE identidade_genero (id_identidade_genero smallint PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO identidade_genero VALUES (1,'Homem cisgênero'),(2,'Homem transgênero'),(3,'Mulher cisgênero'),
    (4,'Mulher transgênero'),(5,'Não-Binário'),(6,'Outro'),(7,'Travesti');

CREATE TABLE orientacao_sexual (id_orientacao_sexual smallint PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO orientacao_sexual VALUES (1,'Assexual'),(2,'Bissexual'),(3,'Gay'),(4,'Heterossexual'),
    (5,'Lésbica'),(6,'Outro'),(7,'Pansexual');

CREATE TABLE deficiencia (id_deficiencia smallint PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO deficiencia VALUES (7,'Auditiva'),(8,'Visual'),(9,'Física'),(10,'Intelectual/Cognitiva'),
    (11,'TEA'),(12,'Outra');

CREATE TABLE tipo_atendimento (id_tipo_atendimento smallint PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO tipo_atendimento VALUES (1,'Primeira consulta'),(2,'Retorno');

CREATE TABLE tipo_profissional (id_tipo_profissional smallint PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO tipo_profissional VALUES (1,'ACS'),(2,'Enfermeiro'),(3,'Médico');

-- ---------- Pessoa e atendimento ----------
-- id_lote: lote de importacao que originou o registro (fonte pec); nulo nas demais.
CREATE TABLE pessoa (
    id_pessoa                         bigserial PRIMARY KEY,
    id_raca_cor                       smallint REFERENCES raca_cor,
    deseja_informar_orientacao_sexual boolean,   -- NULL = nao perguntado; false = recusou
    id_orientacao_sexual              smallint REFERENCES orientacao_sexual,
    deseja_informar_identidade_genero boolean,
    id_identidade_genero              smallint REFERENCES identidade_genero,
    id_microarea                      integer REFERENCES microarea,
    id_equipe                         text NOT NULL REFERENCES equipe_saude (codigo_equipe),
    data_coleta                       date,
    tem_deficiencia                   boolean,
    nome_social                       text,
    data_nascimento                   date,
    id_lote                           bigint REFERENCES app.import_lote (id_lote),
    CHECK (deseja_informar_orientacao_sexual IS TRUE OR id_orientacao_sexual IS NULL),
    CHECK (deseja_informar_identidade_genero IS TRUE OR id_identidade_genero IS NULL)
);

CREATE TABLE pessoa_deficiencia (
    id_pessoa      bigint   NOT NULL REFERENCES pessoa,
    id_deficiencia smallint NOT NULL REFERENCES deficiencia,
    PRIMARY KEY (id_pessoa, id_deficiencia)
);

CREATE TABLE atendimento (
    id_atendimento        bigserial PRIMARY KEY,
    id_pessoa             bigint NOT NULL REFERENCES pessoa,
    id_equipe             text   NOT NULL REFERENCES equipe_saude (codigo_equipe),
    id_tipo_atendimento   smallint REFERENCES tipo_atendimento,
    id_tipo_profissional  smallint REFERENCES tipo_profissional,
    turno_atendimento     text,
    data_hora_atendimento timestamp NOT NULL,
    idade_no_atendimento  integer CHECK (idade_no_atendimento BETWEEN 0 AND 120),
    id_lote               bigint REFERENCES app.import_lote (id_lote)
);

-- ---------- Referencias ----------
CREATE TABLE censo_raca_cor (
    raca_cor  text PRIMARY KEY,
    populacao bigint,
    ano       integer
);

CREATE TABLE censo_deficiencia (
    tipo_dificuldade text PRIMARY KEY,
    populacao        bigint,
    ano              integer,
    e_total          boolean NOT NULL DEFAULT false   -- linha com o total oficial; nao somar as demais
);

CREATE TABLE ref_populacao_negra_distrito (
    distrito_sanitario_codigo text PRIMARY KEY REFERENCES distrito_sanitario (codigo),
    pct_esperado              numeric CHECK (pct_esperado IS NULL OR pct_esperado BETWEEN 0 AND 1),
    fonte_referencia          text NOT NULL DEFAULT 'SIMULADO'
);
COMMENT ON TABLE ref_populacao_negra_distrito IS
    'Referencia por distrito. Enquanto fonte_referencia = SIMULADO nao e estatistica oficial.';

-- ---------- Indices ----------
CREATE INDEX idx_atend_data_hora    ON atendimento (data_hora_atendimento);
CREATE INDEX idx_atend_equipe_data  ON atendimento (id_equipe, data_hora_atendimento);
CREATE INDEX idx_atend_pessoa       ON atendimento (id_pessoa);
CREATE INDEX idx_atend_profissional ON atendimento (id_tipo_profissional);
CREATE INDEX idx_pessoa_equipe      ON pessoa (id_equipe);
CREATE INDEX idx_pessoa_microarea   ON pessoa (id_microarea);
CREATE INDEX idx_pessoa_raca_cor    ON pessoa (id_raca_cor);
CREATE INDEX idx_unidade_distrito   ON unidade_saude (distrito_sanitario_codigo);

-- ---------- Views do contrato (o app consulta somente estas) ----------
CREATE VIEW v_equipes AS
SELECT e.codigo_equipe, e.nome_equipe, e.tipo_equipe, e.cnes_unidade,
       COALESCE(u.nome_fantasia, u.nome_empresarial) AS unidade,
       u.distrito_sanitario_codigo, e.data_ativacao, e.data_desativacao
FROM equipe_saude e
LEFT JOIN unidade_saude u ON u.cnes = e.cnes_unidade;

CREATE VIEW v_atendimentos AS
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
LEFT JOIN unidade_saude u        ON u.cnes = e.cnes_unidade
LEFT JOIN tipo_atendimento ta    ON ta.id_tipo_atendimento = a.id_tipo_atendimento
LEFT JOIN tipo_profissional tp   ON tp.id_tipo_profissional = a.id_tipo_profissional
LEFT JOIN raca_cor rc            ON rc.id_raca_cor = p.id_raca_cor
LEFT JOIN orientacao_sexual os   ON os.id_orientacao_sexual = p.id_orientacao_sexual
LEFT JOIN identidade_genero ig   ON ig.id_identidade_genero = p.id_identidade_genero;
