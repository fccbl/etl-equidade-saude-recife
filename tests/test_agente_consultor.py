"""Testa a seguranca do agente SEM o modelo de linguagem (o guarda de SQL nao depende dele)."""
import os

import pytest

from src.agent.consultor import ConsultaInsegura, formatar_numero_br, validar_sql

OK = [
    "SELECT count(*) FROM v_atendimentos",
    "select distrito_sanitario_codigo, count(*) from v_atendimentos group by 1 order by 2 desc limit 5;",
    "```sql\nSELECT * FROM vw_completude_por_equipe LIMIT 3\n```",
    "WITH t AS (SELECT distrito_sanitario_codigo AS d FROM v_atendimentos) SELECT d, count(*) FROM t GROUP BY d",
    "SELECT extract(month from data_atendimento) AS m, count(*) FROM v_atendimentos GROUP BY 1",
    "SELECT e.codigo_equipe FROM v_equipes e JOIN unidade_saude u ON u.cnes = e.cnes_unidade LIMIT 3",
    "SELECT a.raca_cor FROM v_atendimentos a WHERE a.idade >= 10 AND a.raca_cor IN ('Preta','Parda') LIMIT 5",
]
RUINS = [
    ("DROP TABLE v_atendimentos", "SELECT"),
    ("SELECT 1; DROP TABLE x", "uma instrucao"),
    ("DELETE FROM atendimento", "SELECT"),
    ("SELECT * FROM v_atendimentos; SELECT 1", "uma instrucao"),
    ("SELECT * FROM pessoa", "nao permitidos"),
    ("SELECT * FROM mock.pessoa", "schema"),
    ('SELECT * FROM "mock"."pessoa"', "aspas"),
    ("SELECT * FROM v_atendimentos, pessoa", "virgula"),
    ("SELECT * FROM v_atendimentos a, atendimento b", "virgula"),
    ("SELECT * FROM log_auditoria", "nao permitidos"),
    ("SELECT * FROM app.usuario_papel", "nao permitidos"),
    ("SELECT * FROM import_lote", "nao permitidos"),
    ("SELECT * FROM pg_catalog.pg_roles", "nao permitidos"),
    ("SELECT * FROM information_schema.tables", "nao permitidos"),
    ("SELECT pg_sleep(30)", "nao permitidos"),
    ("SELECT set_config('x','y',false)", "nao permitidos"),
    ("SELECT 1 -- comentario", "Comentarios"),
    ("SELECT /* x */ 1", "Comentarios"),
    ("SELECT * FROM (SELECT * FROM pessoa) t", "nao permitidos"),
    ("SELECT * FROM v_atendimentos JOIN pessoa USING (id_pessoa)", "nao permitidos"),
    ("COPY v_atendimentos TO '/tmp/x'", "SELECT"),
    ("", "vazia"),
    ("SET ROLE v2_owner", "SELECT"),
    ("WITH x AS (DELETE FROM atendimento RETURNING *) SELECT * FROM x", "nao permitidos"),
]


@pytest.mark.parametrize("sql", OK)
def test_aceita_consultas_validas(sql):
    assert validar_sql(sql)


@pytest.mark.parametrize("sql,motivo", RUINS)
def test_rejeita_consultas_inseguras(sql, motivo):
    with pytest.raises(ConsultaInsegura, match=motivo):
        validar_sql(sql)


def test_numero_brasileiro():
    assert formatar_numero_br(54257) == "54.257" and formatar_numero_br(12.34) == "12,3"


@pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
class TestExecucao:
    def test_executa_e_limita_linhas(self):
        from src.agent.consultor import LIMITE_LINHAS, executar
        cols, linhas = executar("mock", "SELECT id_atendimento FROM v_atendimentos")
        assert cols == ["id_atendimento"] and len(linhas) == LIMITE_LINHAS

    def test_consulta_agregada(self):
        from src.agent.consultor import executar
        _, linhas = executar("mock", "SELECT count(*) FROM v_atendimentos")
        assert linhas[0][0] > 50_000

    def test_nao_escreve_mesmo_que_o_guarda_falhe(self):
        # defesa em profundidade: o papel de leitura nao tem permissao de escrita
        from sqlalchemy import text
        from sqlalchemy.exc import DBAPIError
        from src.core.datasource import obter_engine
        with obter_engine("mock", "v2_leitura").connect() as con:
            with pytest.raises(DBAPIError, match="permission denied|read-only"):
                con.execute(text("DELETE FROM pessoa"))

    def test_tempo_limite(self):
        from sqlalchemy.exc import DBAPIError
        from src.agent import consultor
        antigo = consultor.TEMPO_LIMITE_MS
        consultor.TEMPO_LIMITE_MS = 50
        try:
            with pytest.raises(DBAPIError, match="timeout"):
                consultor.executar("mock", "SELECT count(*) FROM v_atendimentos a JOIN v_atendimentos b "
                                           "ON a.idade = b.idade AND a.raca_cor = b.raca_cor")
        finally:
            consultor.TEMPO_LIMITE_MS = antigo

    def test_rejeita_antes_de_executar(self):
        from src.agent.consultor import executar
        with pytest.raises(ConsultaInsegura):
            executar("mock", "SELECT * FROM pessoa")
