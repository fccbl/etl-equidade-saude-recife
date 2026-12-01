-- =====================================================================
-- Projeto Equidade em Saúde no Recife
-- 02 · Modelo relacional (pessoa, atendimento, microárea e categorias)
--
-- Baseado na modelagem do Felipe (branch modelagem-pessoa), com os dados
-- já ajustados pelo script 01. Roda na branch ajuste-proporcoes-aula9.
-- Não altera a mock_pec_atendimentos: só cria tabelas novas a partir dela.
-- Rode numa única transação.
-- =====================================================================

BEGIN;

-- ---------- Território ----------
CREATE TABLE distrito_sanitario (codigo text PRIMARY KEY, nome text);
INSERT INTO distrito_sanitario VALUES
  ('01','DISTRITO SANITARIO I - RECIFE'), ('02','DISTRITO SANITARIO II RECIFE'),
  ('03','DISTRITO SANITARIO III RECIFE'), ('04','DISTRITO SANITARIO IV RECIFE'),
  ('05','DISTRITO SANITARIO V RECIFE'),   ('06','DISTRITO SANITARIO VI RECIFE'),
  ('07','DISTRITO SANITARIO VII  RECIFE'),('08','DISTRITO SANITARIO VIII  RECIFE');
ALTER TABLE unidades_saude ADD CONSTRAINT fk_unidade_distrito
  FOREIGN KEY (distrito_sanitario_codigo) REFERENCES distrito_sanitario(codigo);

-- ---------- Categorias (nomes e ids da ficha de Cadastro Individual do e-SUS AB) ----------
CREATE TABLE raca_cor (id_raca_cor serial PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO raca_cor VALUES (1,'Amarela'),(2,'Branca'),(3,'Indígena'),(4,'Parda'),(5,'Preta');

CREATE TABLE identidade_genero (id_identidade_genero serial PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO identidade_genero VALUES (1,'Homem cisgênero'),(2,'Homem transgênero'),(3,'Mulher cisgênero'),
  (4,'Mulher transgênero'),(5,'Não-Binário'),(6,'Outro'),(7,'Travesti');

CREATE TABLE orientacao_sexual (id_orientacao_sexual serial PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO orientacao_sexual VALUES (1,'Assexual'),(2,'Bissexual'),(3,'Gay'),(4,'Heterossexual'),
  (5,'Lésbica'),(6,'Outro'),(7,'Pansexual');

CREATE TABLE deficiencia (id_deficiencia serial PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO deficiencia VALUES (7,'Auditiva'),(8,'Visual'),(9,'Física'),(10,'Intelectual/Cognitiva'),(11,'TEA'),(12,'Outra');

CREATE TABLE tipo_atendimento (id_tipo_atendimento serial PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO tipo_atendimento VALUES (1,'Primeira consulta'),(2,'Retorno');

CREATE TABLE tipo_profissional (id_tipo_profissional serial PRIMARY KEY, descricao text NOT NULL UNIQUE);
INSERT INTO tipo_profissional VALUES (1,'ACS'),(2,'Enfermeiro'),(3,'Médico');

SELECT setval('raca_cor_id_raca_cor_seq', 5), setval('identidade_genero_id_identidade_genero_seq', 7),
       setval('orientacao_sexual_id_orientacao_sexual_seq', 7), setval('deficiencia_id_deficiencia_seq', 12),
       setval('tipo_atendimento_id_tipo_atendimento_seq', 2), setval('tipo_profissional_id_tipo_profissional_seq', 3);

-- ---------- Microárea ----------
-- As mesmas 1.654 microáreas da branch do Felipe: de 3 a 5 por equipe, nas
-- 414 equipes com atendimento. Cada item da lista abaixo é
-- "os 7 últimos dígitos do INE" + "quantidade de microáreas" (o INE começa
-- sempre com 000). Os ids saem na mesma ordem da branch dele.
CREATE TABLE microarea (
  id_microarea serial PRIMARY KEY,
  codigo text NOT NULL,
  id_equipe text NOT NULL REFERENCES equipes_saude(codigo_equipe),
  UNIQUE (id_equipe, codigo)
);
INSERT INTO microarea (id_microarea, codigo, id_equipe)
SELECT row_number() OVER (ORDER BY t.ord, g)::int, lpad(g::text, 2, '0'), '000' || left(t.tok, 7)
FROM unnest(string_to_array(
  '01524123,01524203,01524394,01524473,01524555,01524633,01524714,01524985,01525015,01525363,01525524,01525793,'
  || '01525875,01525954,01526095,01526173,01526335,01526684,01526843,01526925,01527065,01527145,01527304,01527573,'
  || '01527653,01527735,01528464,01528545,01528623,01528893,01528973,01529003,01529195,01529273,01529355,01529435,'
  || '01529515,01530013,01530283,01530364,01530444,01530604,01530793,01530874,01531093,01531173,01531253,01531335,'
  || '01531413,01531685,01531763,01531844,01531925,01532065,01532143,01532224,01532303,01532494,01532573,01532654,'
  || '01532733,01532813,01533035,01533113,01533383,01533543,01533704,01533973,01534005,01534194,01534273,01534354,'
  || '01534435,01534514,01534784,01534863,01534943,01535165,01535245,01535325,01535404,01535594,01535674,01535755,'
  || '01535835,01535914,01536054,01536134,01536213,01536484,01536564,01536644,01536725,01536995,01537024,01537104,'
  || '01537373,01537454,01537533,01537614,01537885,01537964,01538185,01538263,01538343,01538423,01538504,01538694,'
  || '01538775,01538854,01538935,01539073,01539155,01539233,01539314,01539583,01539665,01539745,01539823,01539905,'
  || '01540084,01540163,01540325,01540405,01540595,01540674,01540753,01540834,01540914,01541053,01541135,01541213,'
  || '01541483,01541565,01541643,01541724,01541804,01541994,01542025,01542104,01542293,01542374,01542453,01542534,'
  || '01542615,01542884,01542965,01543183,01543263,01543344,01543504,01543694,01543775,01543853,01543933,01544075,'
  || '01544155,01544234,01544315,01544584,01544664,01544743,01544904,01545043,01545125,01545204,01545393,01545474,'
  || '01545555,01545635,01545714,01545985,01546015,01546283,01546365,01546444,01546524,01546603,01546795,01546874,'
  || '01546955,01547095,01547175,01547253,01547334,01547683,01548064,01548143,01548225,01548303,01548493,01548573,'
  || '01548654,01548734,01548814,01549035,01549115,01549384,01549463,01549544,01549623,01549705,01549895,01550045,'
  || '01550124,01550203,01550393,01550473,01550553,01550635,01550714,01550983,01551014,01551285,01551364,01551443,'
  || '01551523,01551604,01551795,01551873,01551954,01552095,01552255,01552333,01552413,01552763,01552843,01552923,'
  || '01553065,01553143,01553223,01553303,01553495,01553575,01553654,01553734,01553815,01554035,01554113,01554383,'
  || '01554463,01554543,01554624,01554704,01554893,01554975,01555005,01555194,01555274,01555434,01555784,01555865,'
  || '01555945,01556084,01556165,01556243,01556324,01556403,01556593,01556673,01556754,01556834,01556913,01557055,'
  || '01557134,01557214,01557644,01557723,01557804,01558025,01558105,01558293,01558373,01558455,01558533,01558615,'
  || '01558883,01558964,01559185,01559264,01559345,01559423,01559503,01559694,01559775,01559853,01559935,01560004,'
  || '01560194,01560274,01560354,01560434,01560513,01560945,01561084,01561165,01561245,14652014,14710904,14713843,'
  || '14764595,14971544,15010113,15090123,15090475,15091013,15396634,15461124,15548913,15553323,15555534,15561505,'
  || '15577183,15577693,15578584,15578663,15590954,15628275,15658265,15825423,15915175,15923435,15939355,16015713,'
  || '16018494,16018735,16032644,16595965,16768653,16906983,17105835,21723054,21723135,23339964,23439084,23441223,'
  || '23992294,23992375,23992455,23992534,23992613,23992884,23992963,23993184,23996525,23997095,23997175,23997255,'
  || '23997414,23997765,23997925,23998065,23998224,23998305,23998574,24001385,24001463,24003595,24003755,24004214,'
  || '24004483,24004725,24004803,24006504,24007904,24008125,24008205,24008394,24008553,24008634,24012744,24022703,'
  || '24022974,24023274,24023435,24025725,24059463,24140665,24140745,24140904,24141394,24170494,24170575,24171704,'
  || '24178395,24178553,24210113,24223953,24251655,24251734,24261885,24267574,24277884,24278184,24278264,24278345,'
  || '24278503,24278694,24291285,24295274,24357484,24357565,24357643,24357805,24357995,24369654,24377674,24433334,'
  || '24445773,24446153,24474954,24475094,24498624,24585513', ',')) WITH ORDINALITY t(tok, ord),
  generate_series(1, right(t.tok, 1)::int) g;
SELECT setval('microarea_id_microarea_seq', (SELECT max(id_microarea) FROM microarea));

-- ---------- Pessoa ----------
-- Uma pessoa por atendimento (id_pessoa = id_atendimento da mock).
-- Novidades em relação à versão do Felipe:
--   * colunas "deseja_informar_*", que separam quem respondeu "Não" de quem
--     não teve o campo coletado, com regra no banco (CHECK);
--   * data_nascimento sorteada dentro do ano compatível com a idade.
-- A microárea é sorteada entre as microáreas da própria equipe.
CREATE TABLE pessoa (
  id_pessoa serial PRIMARY KEY,
  id_raca_cor int REFERENCES raca_cor,
  deseja_informar_orientacao_sexual boolean,
  id_orientacao_sexual int REFERENCES orientacao_sexual,
  deseja_informar_identidade_genero boolean,
  id_identidade_genero int REFERENCES identidade_genero,
  id_microarea int NOT NULL REFERENCES microarea,
  id_equipe text NOT NULL REFERENCES equipes_saude(codigo_equipe),
  data_coleta date,
  tem_deficiencia boolean,
  nome_social text,
  data_nascimento date,
  CHECK (deseja_informar_orientacao_sexual IS TRUE OR id_orientacao_sexual IS NULL),
  CHECK (deseja_informar_identidade_genero IS TRUE OR id_identidade_genero IS NULL)
);
WITH mm AS (SELECT id_equipe, min(id_microarea) mn, count(*) k FROM microarea GROUP BY 1)
INSERT INTO pessoa
SELECT m.id_atendimento,
       r.id_raca_cor,
       CASE m.deseja_informar_orientacao_sexual WHEN 'Sim' THEN true WHEN 'Não' THEN false END,
       o.id_orientacao_sexual,
       CASE m.deseja_informar_identidade_genero WHEN 'Sim' THEN true WHEN 'Não' THEN false END,
       g.id_identidade_genero,
       mm.mn + floor((('x' || substr(md5(m.id_atendimento::text || ':microarea'), 1, 8))::bit(32)::bigint / 4294967296.0) * mm.k)::int,
       m.codigo_equipe,
       m.data_atendimento,
       CASE WHEN m.deficiencia_tipo IS NULL THEN NULL WHEN m.deficiencia_tipo = 'Nenhuma' THEN false ELSE true END,
       m.nome_social,
       (m.data_atendimento - make_interval(years => m.idade))::date
         - floor((('x' || substr(md5(m.id_atendimento::text || ':nascimento'), 1, 8))::bit(32)::bigint / 4294967296.0) * 365)::int
FROM mock_pec_atendimentos m
JOIN mm ON mm.id_equipe = m.codigo_equipe
LEFT JOIN raca_cor r ON r.descricao = m.raca_cor
LEFT JOIN orientacao_sexual o ON o.descricao = m.orientacao_sexual
LEFT JOIN identidade_genero g ON g.descricao = CASE m.identidade_genero
    WHEN 'Homem trans' THEN 'Homem transgênero'
    WHEN 'Mulher trans' THEN 'Mulher transgênero'
    WHEN 'Não-binário' THEN 'Não-Binário'
    ELSE m.identidade_genero END;
SELECT setval('pessoa_id_pessoa_seq', (SELECT max(id_pessoa) FROM pessoa));

-- ---------- Deficiência por pessoa (categorias da ficha) ----------
-- enxergar -> Visual; ouvir -> Auditiva; andar e pegar objetos -> Física;
-- funções mentais -> Intelectual/Cognitiva.
CREATE TABLE pessoa_deficiencia (
  id_pessoa int NOT NULL REFERENCES pessoa,
  id_deficiencia int NOT NULL REFERENCES deficiencia,
  PRIMARY KEY (id_pessoa, id_deficiencia)
);
INSERT INTO pessoa_deficiencia
SELECT id_atendimento,
       CASE WHEN deficiencia_tipo LIKE '%enxergar%' THEN 8
            WHEN deficiencia_tipo LIKE '%ouvir%' THEN 7
            WHEN deficiencia_tipo LIKE '%andar%' OR deficiencia_tipo LIKE '%pegar%' THEN 9
            WHEN deficiencia_tipo LIKE '%funções mentais%' THEN 10 END
FROM mock_pec_atendimentos
WHERE deficiencia_tipo IS NOT NULL AND deficiencia_tipo <> 'Nenhuma';

-- ---------- Atendimento ----------
-- Hora sorteada entre 7h00 e 16h59.
CREATE TABLE atendimento (
  id_atendimento serial PRIMARY KEY,
  id_pessoa int NOT NULL REFERENCES pessoa,
  id_equipe text NOT NULL REFERENCES equipes_saude(codigo_equipe),
  id_tipo_atendimento int REFERENCES tipo_atendimento,
  id_tipo_profissional int REFERENCES tipo_profissional,
  data_hora_atendimento timestamp NOT NULL,
  idade_no_atendimento int CHECK (idade_no_atendimento BETWEEN 0 AND 130)
);
INSERT INTO atendimento
SELECT m.id_atendimento, m.id_atendimento, m.codigo_equipe, ta.id_tipo_atendimento, tp.id_tipo_profissional,
       m.data_atendimento + make_interval(
         hours => 7 + floor((('x' || substr(md5(m.id_atendimento::text || ':hora'), 1, 8))::bit(32)::bigint / 4294967296.0) * 10)::int,
         mins  => floor((('x' || substr(md5(m.id_atendimento::text || ':minuto'), 1, 8))::bit(32)::bigint / 4294967296.0) * 60)::int),
       m.idade
FROM mock_pec_atendimentos m
LEFT JOIN tipo_atendimento ta ON ta.descricao = m.tipo_atendimento
LEFT JOIN tipo_profissional tp ON tp.descricao = m.profissional_tipo;
SELECT setval('atendimento_id_atendimento_seq', (SELECT max(id_atendimento) FROM atendimento));

-- ---------- Índices ----------
CREATE INDEX idx_atend_data_hora    ON atendimento (data_hora_atendimento);
CREATE INDEX idx_atend_equipe       ON atendimento (id_equipe);
CREATE INDEX idx_atend_pessoa       ON atendimento (id_pessoa);
CREATE INDEX idx_atend_profissional ON atendimento (id_tipo_profissional);
CREATE INDEX idx_atend_tipo         ON atendimento (id_tipo_atendimento);
CREATE INDEX idx_pessoa_equipe      ON pessoa (id_equipe);
CREATE INDEX idx_pessoa_identidade  ON pessoa (id_identidade_genero);
CREATE INDEX idx_pessoa_microarea   ON pessoa (id_microarea);
CREATE INDEX idx_pessoa_orientacao  ON pessoa (id_orientacao_sexual);
CREATE INDEX idx_pessoa_raca_cor    ON pessoa (id_raca_cor);
CREATE INDEX idx_pdef_deficiencia   ON pessoa_deficiencia (id_deficiencia);

COMMIT;

-- ---------- Como chegar ao distrito pelo modelo ----------
-- SELECT u.distrito_sanitario_codigo, count(*)
--   FROM pessoa p
--   JOIN equipes_saude e ON e.codigo_equipe = p.id_equipe
--   JOIN unidades_saude u ON u.cnes = e.cnes_unidade
--  GROUP BY 1 ORDER BY 1;
