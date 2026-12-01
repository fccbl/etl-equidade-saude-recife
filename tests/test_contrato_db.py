"""Confere que o banco da v2 tem os schemas e o contrato esperados. Pula sem NEON_DATABASE_URL."""
import os

import pytest
from sqlalchemy import create_engine, text

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")

TABELAS = {"distrito_sanitario", "unidade_saude", "equipe_saude", "microarea", "pessoa",
           "pessoa_deficiencia", "atendimento", "censo_raca_cor", "censo_deficiencia",
           "ref_populacao_negra_distrito", "raca_cor", "identidade_genero", "orientacao_sexual",
           "deficiencia", "tipo_atendimento", "tipo_profissional"}


@pytest.fixture(scope="module")
def con():
    from src.core.config import database_url
    with create_engine(database_url()).connect() as c:
        yield c


@pytest.mark.parametrize("fonte", ["api", "mock", "pec"])
def test_schema_tem_contrato(con, fonte):
    achadas = {r[0] for r in con.execute(text(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = :s"), {"s": fonte})}
    assert TABELAS <= achadas
    views = {r[0] for r in con.execute(text(
        "SELECT table_name FROM information_schema.views WHERE table_schema = :s"), {"s": fonte})}
    assert {"v_atendimentos", "v_equipes"} <= views


def test_travesti_existe_nas_categorias(con):
    n = con.execute(text("SELECT count(*) FROM mock.identidade_genero WHERE descricao = 'Travesti'")).scalar()
    assert n == 1


def test_esta_no_banco_da_v2(con):
    # A v2 usa banco separado da v1 (mesmo projeto Neon, database diferente).
    assert con.execute(text("SELECT current_database()")).scalar() == "equidade_v2"


@pytest.mark.parametrize("fonte", ["api", "mock", "pec"])
def test_view_de_unidades_para_o_mapa_tem_coordenadas_do_recife(con, fonte):
    linhas = con.execute(text(
        f"SELECT count(*), min(latitude), max(latitude), min(longitude), max(longitude), sum(equipes_esf) FROM {fonte}.v_unidades_mapa")).one()
    n, lat_min, lat_max, lon_min, lon_max, esf = linhas
    assert n > 400 and esf > 0
    assert -8.20 <= lat_min and lat_max <= -7.90 and -35.05 <= lon_min and lon_max <= -34.80      # so unidades dentro do Recife


@pytest.mark.parametrize("fonte", ["api", "mock", "pec"])
def test_view_pessoa_ficha_nao_expoe_identificadores_e_leitura_so_le(con, fonte):
    colunas = {r[0] for r in con.execute(text(
        "SELECT column_name FROM information_schema.columns WHERE table_schema = :s AND table_name = 'v_pessoa_ficha'"), {"s": fonte})}
    assert {"id_pessoa", "raca_cor", "deficiencia_tipo", "microarea", "codigo_equipe", "ubs", "distrito_sanitario_codigo"} <= colunas
    assert not colunas & {"cpf", "cns", "nome", "id_externo", "telefone", "email", "endereco"}
    privilegios = {r[0] for r in con.execute(text(
        "SELECT privilege_type FROM information_schema.role_table_grants "
        "WHERE table_schema = :s AND table_name = 'v_pessoa_ficha' AND grantee = 'v2_leitura'"), {"s": fonte})}
    assert privilegios == {"SELECT"}


def test_rotulo_da_fonte_mock_e_dados_estatisticos(con):
    # Migracao 018: o rotulo exibido pela API deixou de ser "Simulacao".
    rotulo = con.execute(text("SELECT rotulo FROM app.fonte_metadados WHERE fonte = 'mock'")).scalar()
    assert rotulo == "Dados estatísticos (SINTÉTICOS)"
