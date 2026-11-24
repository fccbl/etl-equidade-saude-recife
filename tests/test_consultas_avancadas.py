"""Consultas avancadas da Etapa 04 na v2: o SQL tem a tecnica pedida e o resultado respeita a definicao. Leem a fonte mock (SELECT)."""
import os
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.app import consultas_avancadas as CA
from src.app.dados import _ler

PAGINA = Path(__file__).resolve().parents[1] / "src" / "app" / "paginas" / "consultas_avancadas.py"


def test_cada_consulta_usa_a_tecnica_pedida_e_parametros_ligados():
    assert "LEFT JOIN v_atendimentos" in CA.SQL_ANTI_JOIN and "a.id_atendimento IS NULL" in CA.SQL_ANTI_JOIN
    assert "FULL OUTER JOIN" in CA.SQL_FULL_OUTER_JOIN
    for sql in (CA.SQL_SUBCONSULTA_MEDIA, CA.SQL_SUBCONSULTA_PROPORCAO):
        assert len(re.findall(r"[(]\s*SELECT", sql)) >= 2                 # subconsulta escalar (entre parenteses)
    for sql in (CA.SQL_ANTI_JOIN, CA.SQL_FULL_OUTER_JOIN, CA.SQL_SUBCONSULTA_MEDIA, CA.SQL_SUBCONSULTA_PROPORCAO):
        assert "%" not in sql and "{" not in sql                           # nada de texto colado no SQL


pytestmark_db = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")


@pytestmark_db
def test_anti_join_so_traz_equipes_ativas_sem_atendimento_na_janela():
    sem = _ler("mock", CA.SQL_ANTI_JOIN, dias=90)
    ativas = _ler("mock", "SELECT codigo_equipe FROM v_equipes WHERE data_desativacao IS NULL")
    com = _ler("mock", "SELECT DISTINCT codigo_equipe FROM v_atendimentos WHERE data_atendimento >= CURRENT_DATE - 90 "
                       "AND data_atendimento <= CURRENT_DATE")
    assert set(sem["codigo_equipe"]) == set(ativas["codigo_equipe"]) - set(com["codigo_equipe"])
    assert len(_ler("mock", CA.SQL_ANTI_JOIN, dias=365)) <= len(sem)       # janela maior: menos equipes paradas


@pytestmark_db
def test_full_outer_join_mantem_os_distritos_dos_dois_lados():
    d = _ler("mock", CA.SQL_FULL_OUTER_JOIN, dias=90)
    assert d["distrito_sanitario_codigo"].is_unique and len(d) >= 8
    assert set(d["origem_dos_registros"]) <= {"Cadastro (CNES) e atendimentos", "Somente cadastro (CNES)", "Somente atendimentos"}
    # no cadastro publico nao ha atendimentos: todo distrito vem "somente cadastro"
    p = _ler("api", CA.SQL_FULL_OUTER_JOIN, dias=90)
    assert set(p["origem_dos_registros"]) == {"Somente cadastro (CNES)"} and (p["atendimentos_na_janela"] == 0).all()


@pytestmark_db
def test_subconsulta_da_media_so_traz_equipes_acima_da_media():
    d = _ler("mock", CA.SQL_SUBCONSULTA_MEDIA)
    assert len(d) > 0 and (d["total_atendimentos"] > d["media_das_equipes"]).all()
    todos = _ler("mock", "SELECT codigo_equipe, count(*) AS n FROM v_atendimentos GROUP BY 1")
    assert abs(float(d["media_das_equipes"].iloc[0]) - todos["n"].mean()) < 0.06       # a media e a de TODAS as equipes com atendimento


@pytestmark_db
def test_subconsulta_da_proporcao_so_traz_distritos_acima_do_municipio():
    d = _ler("mock", CA.SQL_SUBCONSULTA_PROPORCAO, categorias=["Preta", "Parda"])
    assert len(d) > 0 and (d["percentual_distrital"] >= d["percentual_municipal"] - 0.05).all()
    assert d["percentual_distrital"].is_monotonic_decreasing
    nada = _ler("mock", CA.SQL_SUBCONSULTA_PROPORCAO, categorias=["Categoria que nao existe"])
    assert nada.empty


@pytestmark_db
def test_pagina_roda_na_simulacao_e_explica_na_fonte_publica():
    at = AppTest.from_file(str(PAGINA), default_timeout=120)
    at.session_state["fonte"] = "mock"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.tabs) == 4 and len(at.slider) == 2
    pub = AppTest.from_file(str(PAGINA), default_timeout=120)
    pub.session_state["fonte"] = "api"
    pub.run()
    assert not pub.exception and "sem atendimentos" in pub.info[0].body.lower()
