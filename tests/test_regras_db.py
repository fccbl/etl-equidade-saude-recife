"""Testa a camada de regras (Etapa 04) no banco. Cada teste roda numa transacao que e DESFEITA.

Requer o schema `mock` carregado (python -m src.mock_service.carregar_mock).
"""
import os

import pytest
from sqlalchemy import text

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")


@pytest.fixture()
def con():
    from src.core.datasource import obter_engine
    conexao = obter_engine("mock").connect()
    tx = conexao.begin()
    try:
        yield conexao
    finally:
        tx.rollback()
        conexao.close()


def _equipe(con) -> str:
    return con.execute(text("SELECT codigo_equipe FROM equipe_saude LIMIT 1")).scalar()


def _nova_pessoa(con, nascimento: str, coleta: str = "2026-06-15") -> int:
    return con.execute(text(
        "INSERT INTO pessoa (id_equipe, data_nascimento, data_coleta, deseja_informar_orientacao_sexual, "
        "id_orientacao_sexual, deseja_informar_identidade_genero, id_identidade_genero, nome_social) "
        "VALUES (:e, :n, :c, true, 3, true, 7, 'Preenchido') RETURNING id_pessoa"),
        {"e": _equipe(con), "n": nascimento, "c": coleta}).scalar()


def _lgbt(con, id_pessoa: int):
    return con.execute(text(
        "SELECT deseja_informar_orientacao_sexual, id_orientacao_sexual, deseja_informar_identidade_genero, "
        "id_identidade_genero, nome_social FROM pessoa WHERE id_pessoa = :i"), {"i": id_pessoa}).one()


def test_trigger_limpa_menor_de_10(con):
    assert _lgbt(con, _nova_pessoa(con, "2018-06-16")) == (None, None, None, None, None)   # 7 anos


def test_trigger_limite_exato_dos_10_anos(con):
    assert _lgbt(con, _nova_pessoa(con, "2016-06-16"))[1] is None      # 9 anos e 364 dias: limpa
    assert _lgbt(con, _nova_pessoa(con, "2016-06-15"))[1] == 3         # faz 10 anos na coleta: mantem


def test_trigger_vale_tambem_no_update(con):
    pid = _nova_pessoa(con, "1990-01-01")
    assert _lgbt(con, pid)[1] == 3
    con.execute(text("UPDATE pessoa SET data_nascimento = '2020-01-01' WHERE id_pessoa = :i"), {"i": pid})
    assert _lgbt(con, pid) == (None, None, None, None, None)


def test_auditoria_registra_insert_update_delete(con):
    pid = _nova_pessoa(con, "1990-01-01")
    con.execute(text("UPDATE pessoa SET nome_social = 'Outro' WHERE id_pessoa = :i"), {"i": pid})
    con.execute(text("DELETE FROM pessoa WHERE id_pessoa = :i"), {"i": pid})
    ops = [r[0] for r in con.execute(text(
        "SELECT operacao FROM log_auditoria WHERE tabela = 'pessoa' AND id_registro = :i ORDER BY id_log"),
        {"i": str(pid)})]
    assert ops == ["INSERT", "UPDATE", "DELETE"]
    antes, depois = con.execute(text(
        "SELECT dados_anteriores ->> 'nome_social', dados_novos ->> 'nome_social' FROM log_auditoria "
        "WHERE tabela = 'pessoa' AND id_registro = :i AND operacao = 'UPDATE'"), {"i": str(pid)}).one()
    assert (antes, depois) == ("Preenchido", "Outro")


def test_papeis_do_app_nao_leem_log_auditoria(con):
    for papel in ("v2_leitura", "v2_importador"):
        assert not con.execute(text("SELECT has_table_privilege(:p, 'mock.log_auditoria', 'SELECT')"),
                               {"p": papel}).scalar()
        assert con.execute(text("SELECT has_table_privilege(:p, 'mock.v_atendimentos', 'SELECT')"),
                           {"p": papel}).scalar()


@pytest.mark.parametrize("valor,faixa", [(None, "Sem dados"), (0, "Baixa"), (49.9, "Baixa"), (50, "Moderada"),
                                         (79.9, "Moderada"), (80, "Alta"), (100, "Alta")])
def test_classificar_completude(con, valor, faixa):
    assert con.execute(text("SELECT fn_classificar_completude(CAST(:v AS numeric))"), {"v": valor}).scalar() == faixa


def test_classificar_completude_fora_do_intervalo(con):
    with pytest.raises(Exception, match="entre 0 e 100"):
        con.execute(text("SELECT fn_classificar_completude(101)"))


def test_funcao_percentual_preto_pardo_bate_com_a_view(con):
    for dist in ("01", "05"):
        f = con.execute(text("SELECT fn_percentual_preto_ou_pardo_distrito(:d)"), {"d": dist}).scalar()
        v = con.execute(text("SELECT percentual_preto_ou_pardo_observado FROM vw_equidade_distrital "
                             "WHERE distrito_sanitario_codigo = :d"), {"d": dist}).scalar()
        assert f == v and 55 < float(f) < 66          # Censo: 60,8% (preta + parda)


def test_vw_equidade_distrital(con):
    linhas = con.execute(text("SELECT * FROM vw_equidade_distrital ORDER BY 1")).mappings().all()
    assert len(linhas) == 8
    total = sum(r["total_atendimentos"] for r in linhas)
    assert total == con.execute(text("SELECT count(*) FROM atendimento")).scalar()
    assert all(r["referencia_simulada"] for r in linhas)         # referencia por distrito e ilustrativa
    assert sum(r["total_equipes"] for r in linhas) > 400


def test_vw_completude_por_equipe_usa_taxa_de_pergunta(con):
    r = con.execute(text("SELECT * FROM vw_completude_por_equipe WHERE total_atendimentos > 0 LIMIT 1")).mappings().one()
    # quem aceitou responder nunca excede quem foi perguntado
    assert r["taxa_resposta_orientacao_entre_perguntados_pct"] is None or \
        float(r["taxa_resposta_orientacao_entre_perguntados_pct"]) <= 100
    n_perguntou, n_informou = con.execute(text(
        "SELECT count(deseja_informar_orientacao_sexual), count(orientacao_sexual) FROM v_atendimentos")).one()
    assert n_perguntou > n_informou > 0            # os "Nao" contam como perguntados, nao como falta


def test_sp_atualizar_atendimento(con):
    idt = con.execute(text("SELECT id_atendimento FROM v_atendimentos WHERE raca_cor IS NOT NULL LIMIT 1")).scalar()
    con.execute(text("CALL sp_atualizar_atendimento(:i, DATE '2026-03-10', 'Retorno', 'Tarde', 'Parda', 'Visual')"),
                {"i": idt})
    r = con.execute(text("SELECT data_atendimento, tipo_atendimento, turno_atendimento, raca_cor, deficiencia_tipo "
                         "FROM v_atendimentos WHERE id_atendimento = :i"), {"i": idt}).one()
    assert (str(r[0]), r[1], r[2], r[3], r[4]) == ("2026-03-10", "Retorno", "Tarde", "Parda", "Visual")
    con.execute(text("CALL sp_atualizar_atendimento(:i, NULL, 'Retorno', 'Tarde', 'Parda', 'Nenhuma')"), {"i": idt})
    assert con.execute(text("SELECT deficiencia_tipo, data_atendimento FROM v_atendimentos WHERE id_atendimento = :i"),
                       {"i": idt}).one() == ("Nenhuma", r[0])        # data NULL mantem a atual


def test_sp_atualizar_atendimento_erros(con):
    with pytest.raises(Exception, match="nao encontrado"):
        con.execute(text("CALL sp_atualizar_atendimento(-1, NULL, NULL, NULL, NULL, NULL)"))


def test_sp_planejar_capacitacao_respeita_vagas_por_distrito(con):
    con.execute(text("CALL sp_planejar_capacitacao_com_cursor(10)"))
    por_distrito = con.execute(text(
        "SELECT distrito_sanitario_codigo, sum(sessoes_alocadas), count(*) FILTER (WHERE status_alocacao = 'Alocado'), "
        "count(*) FROM plano_capacitacao_equipes GROUP BY 1")).all()
    assert len(por_distrito) == 8
    assert all(alocadas <= 10 for _, alocadas, _, _ in por_distrito)
    assert all(n_aloc < n_total for _, _, n_aloc, n_total in por_distrito)     # nem todas cabem com 10 vagas
    # equipes de menor completude entram primeiro dentro do distrito
    pior = con.execute(text(
        "SELECT status_alocacao FROM plano_capacitacao_equipes WHERE distrito_sanitario_codigo = '01' "
        "ORDER BY completude_raca_cor_pct, codigo_equipe LIMIT 1")).scalar()
    assert pior == "Alocado"
    with pytest.raises(Exception, match="vagas por distrito"):
        con.execute(text("CALL sp_planejar_capacitacao_com_cursor(-1)"))
