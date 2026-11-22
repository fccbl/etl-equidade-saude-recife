"""O ponto de entrada monta a navegacao, o seletor de fonte e o selo."""
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
ENTRADA = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def test_entrada_carrega_com_seletor_de_fonte_e_selo():
    at = AppTest.from_file(str(ENTRADA), default_timeout=120).run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["fonte"] == "mock"                              # fonte padrao
    assert any("SINTÉTICOS" in (w.proto.title or "") for w in at.warning)   # selo de dado sintetico


def test_versao_final_sem_mock_e_sem_modulo_academico(monkeypatch):
    """EQUIDADOS_FONTES=api,pec: sem seletor de simulacao, sem selo de sintetico, e a fonte ?fonte=mock cai na padrao."""
    monkeypatch.setenv("EQUIDADOS_FONTES", "api,pec")
    monkeypatch.setenv("EQUIDADOS_MODULO_ACADEMICO", "0")
    at = AppTest.from_file(str(ENTRADA), default_timeout=120).run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["fonte"] == "api"
    assert not any("SINTÉTICOS" in (w.proto.title or "") for w in at.warning)
