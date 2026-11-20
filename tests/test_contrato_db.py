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
