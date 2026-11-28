"""Gestao de dados do schema mock (migracao 012): CRUD de 4 tabelas, procedimentos, funcoes e triggers. Precisa de banco de TESTE.

Tudo que os testes criam usa chaves TESTE-GD-* e e removido ao final.
"""
import os
from datetime import date, datetime

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src.app import gestao_dados as G
from src.core.datasource import obter_engine

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
ADM, ANA = "adm.gd@exemplo.invalid", "ana.gd@exemplo.invalid"
UNI, EQP = "TESTE-GD-U", "TESTE-GD-EQ"


def _limpar(dono):
    with dono.begin() as c:
        pessoas = [r[0] for r in c.execute(text("SELECT id_pessoa FROM mock.pessoa WHERE id_equipe = :e"), {"e": EQP})]
        atends = [r[0] for r in c.execute(text("SELECT id_atendimento FROM mock.atendimento WHERE id_equipe = :e"), {"e": EQP})]
        c.execute(text("DELETE FROM mock.atendimento WHERE id_equipe = :e"), {"e": EQP})
        c.execute(text("DELETE FROM mock.pessoa_deficiencia WHERE id_pessoa = ANY(:p)"), {"p": pessoas})
        c.execute(text("DELETE FROM mock.pessoa WHERE id_equipe = :e"), {"e": EQP})
        c.execute(text("DELETE FROM mock.equipe_saude WHERE codigo_equipe = :e"), {"e": EQP})
        c.execute(text("DELETE FROM mock.unidade_saude WHERE cnes = :u"), {"u": UNI})
        c.execute(text("DELETE FROM mock.log_auditoria WHERE (tabela = 'unidade_saude' AND id_registro = :u) "
                       "OR (tabela = 'equipe_saude' AND id_registro = :e) "
                       "OR (tabela = 'pessoa' AND id_registro = ANY(:p)) OR (tabela = 'atendimento' AND id_registro = ANY(:a))"),
                  {"u": UNI, "e": EQP, "p": [str(i) for i in pessoas], "a": [str(i) for i in atends]})
        c.execute(text("DELETE FROM app.usuario_papel WHERE email IN (:a, :n)"), {"a": ADM, "n": ANA})


@pytest.fixture()
def ambiente():
    dono = obter_engine("api")
    _limpar(dono)
    with dono.begin() as c:
        c.execute(text("INSERT INTO app.usuario_papel (email, papel) VALUES (:a, 'super_admin'), (:n, 'analista')"), {"a": ADM, "n": ANA})
    yield dono
    _limpar(dono)


def _estrutura():
    G.salvar_unidade(ADM, True, UNI, "Unidade de teste", "Boa Vista", None, "UBS")
    G.salvar_equipe(ADM, True, EQP, "Equipe de teste", "ESF - EQUIPE DE SAUDE DA FAMILIA", UNI, date(2024, 1, 1), None)


def test_analista_nao_escreve(ambiente):
    with pytest.raises(G.DadoInvalido, match="administradores"):
        G.salvar_unidade(ANA, True, UNI, "x", None, None, None)
    with pytest.raises(G.DadoInvalido, match="administradores"):
        G.planejar_capacitacao(ANA, 3)
    with pytest.raises(G.DadoInvalido, match="administradores"):
        G.ler_auditoria(ANA)
    assert G.listar_unidades(UNI).empty


def test_login_de_leitura_nao_executa_as_funcoes_de_escrita(ambiente):
    with pytest.raises(DBAPIError):
        with obter_engine("mock", "v2_leitura").begin() as con:
            con.execute(text("SELECT mock.gd_salvar_unidade(:a, true, 'TESTE-GD-X', 'x', null, null, null)"), {"a": ADM})


def test_crud_unidade_e_equipe(ambiente):
    _estrutura()
    assert G.listar_unidades(UNI)["cnes"].tolist() == [UNI]
    with pytest.raises(G.DadoInvalido, match="Ja existe"):
        G.salvar_unidade(ADM, True, UNI, "outra", None, None, None)
    with pytest.raises(G.DadoInvalido, match="inexistente"):
        G.salvar_equipe(ADM, True, "TESTE-GD-EQ2", "x", None, "NAO-EXISTE", None, None)
    with pytest.raises(G.DadoInvalido, match="anterior"):
        G.salvar_equipe(ADM, False, EQP, "x", None, UNI, date(2024, 5, 1), date(2024, 1, 1))
    G.salvar_unidade(ADM, False, UNI, "Nome novo", "Casa Amarela", None, "UBS")
    assert G.obter("unidade_saude", UNI)["nome_fantasia"] == "Nome novo"
    G.salvar_equipe(ADM, False, EQP, "Equipe renomeada", None, UNI, date(2024, 1, 1), date(2025, 1, 1))
    assert G.obter("equipe_saude", EQP)["nome_equipe"] == "Equipe renomeada"
    with pytest.raises(G.DadoInvalido, match="possui equipes"):
        G.excluir_unidade(ADM, UNI)
    G.excluir_equipe(ADM, EQP)
    G.excluir_unidade(ADM, UNI)
    assert G.obter("unidade_saude", UNI) is None and G.obter("equipe_saude", EQP) is None


def test_crud_pessoa_atendimento_e_procedimento(ambiente):
    _estrutura()
    pessoa = G.salvar_pessoa(ADM, None, EQP, date(1990, 1, 1), date(2025, 1, 1), "Parda", False, True, "Heterossexual", None, None, None)
    with pytest.raises(G.DadoInvalido, match="marque que a pessoa deseja informar"):
        G.salvar_pessoa(ADM, None, EQP, date(1990, 1, 1), date(2025, 1, 1), None, None, None, "Gay", None, None, None)
    atd = G.salvar_atendimento(ADM, None, pessoa, EQP, "Retorno", "ACS", "Manhã", datetime(2025, 2, 3, 9, 30), 35)
    assert G.obter("atendimento", atd)["profissional"] == "ACS"
    with pytest.raises(G.DadoInvalido, match="possui atendimentos"):
        G.excluir_pessoa(ADM, pessoa)

    G.salvar_atendimento(ADM, atd, pessoa, EQP, "Primeira consulta", "Enfermeiro", "Tarde", datetime(2025, 2, 4, 14, 0), 36)
    assert G.obter("atendimento", atd)["tipo_atendimento"] == "Primeira consulta"

    G.executar_atualizar_atendimento(ADM, atd, date(2025, 3, 1), "Retorno", "Noite", "Preta", "Nenhuma")   # sp_atualizar_atendimento
    depois = G.obter("atendimento", atd)
    assert depois["tipo_atendimento"] == "Retorno" and depois["turno_atendimento"] == "Noite"
    assert G.obter("pessoa", pessoa)["raca_cor"] == "Preta"
    with pytest.raises(G.DadoInvalido, match="invalida"):
        G.executar_atualizar_atendimento(ADM, atd, None, "Retorno", None, "Cor que nao existe", None)

    G.excluir_atendimento(ADM, atd)
    G.excluir_pessoa(ADM, pessoa)
    assert G.obter("pessoa", pessoa) is None


def test_trigger_limpa_dados_de_menor_de_10_anos(ambiente):
    _estrutura()
    demo = G.demonstrar_trigger_menor_10(ADM)
    assert demo["enviado"]["nome_social"] == "Nome Social de Teste" and demo["enviado"]["id_orientacao_sexual"] is not None
    g = demo["gravado"]
    assert g["nome_social"] is None and g["id_orientacao_sexual"] is None and g["id_identidade_genero"] is None
    assert G.obter("pessoa", demo["id_pessoa_teste"]) is None            # a pessoa de teste foi removida
    with ambiente.begin() as c:
        c.execute(text("DELETE FROM mock.log_auditoria WHERE tabela = 'pessoa' AND id_registro = :i"), {"i": str(demo["id_pessoa_teste"])})


def test_trigger_de_auditoria_registra_o_crud(ambiente):
    _estrutura()
    G.salvar_unidade(ADM, False, UNI, "Alterada", "Boa Vista", None, "UBS")
    log = G.ler_auditoria(ADM, "unidade_saude", 100)
    ops = log[log["id_registro"] == UNI]["operacao"].tolist()
    assert "INSERT" in ops and "UPDATE" in ops
    atualizacao = log[(log["id_registro"] == UNI) & (log["operacao"] == "UPDATE")].iloc[0]
    assert atualizacao["dados_anteriores"]["nome_fantasia"] == "Unidade de teste" and atualizacao["dados_novos"]["nome_fantasia"] == "Alterada"


def test_funcoes_do_banco(ambiente):
    assert [G.classificar_completude(p) for p in (30, 65, 90)] == ["Baixa", "Moderada", "Alta"]
    with pytest.raises(G.DadoInvalido, match="entre 0 e 100"):
        G.classificar_completude(120)
    v = G.percentual_preto_pardo("01")
    assert v is None or 0 <= v <= 100


def test_plano_de_capacitacao_executa_e_respeita_as_vagas(ambiente):
    plano = G.planejar_capacitacao(ADM, 2)
    with pytest.raises(G.DadoInvalido, match=">= 0"):
        G.planejar_capacitacao(ADM, -1)
    if not plano.empty:
        assert (plano.groupby("distrito")["sessoes_alocadas"].sum() <= 2).all()
