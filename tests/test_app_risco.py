"""Teste de fumaca da pagina de risco (ML). Le o banco da v2; requer uma execucao de ML gravada (python -m src.ml.executar)."""
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
PAGINA = Path(__file__).resolve().parents[1] / "src" / "app" / "paginas" / "risco.py"


@pytest.fixture(autouse=True)
def sem_rede_do_mlflow(monkeypatch):
    monkeypatch.setenv("MLFLOW_PUBLIC_URL", "")                    # estes testes nao dependem do servidor MLflow do Render


def abrir(fonte: str) -> AppTest:
    at = AppTest.from_file(str(PAGINA), default_timeout=120)
    at.session_state["fonte"] = fonte
    return at.run()


def test_pagina_de_risco_mostra_modelo_e_controle():
    at = abrir("mock")
    assert not at.exception, [e.value for e in at.exception]
    rotulos = {m.label for m in at.metric}
    assert {"Mês previsto", "Equipes em risco alto", "AUC no teste", "AUC no controle negativo"} <= rotulos
    assert any("estatísticos" in w.body for w in at.warning)               # aviso de escopo sempre presente na simulacao
    auc = float(next(m for m in at.metric if m.label == "AUC no teste").value.replace(",", "."))
    ctrl = float(next(m for m in at.metric if m.label == "AUC no controle negativo").value.replace(",", "."))
    assert auc > 0.9 and ctrl < 0.7


def test_pagina_de_risco_na_fonte_publica_para():
    at = abrir("api")
    assert not at.exception and at.info and not at.metric


def test_pagina_de_risco_mostra_o_rastreio_no_mlflow(monkeypatch):
    from src.app import mlflow_rastreio as M

    def sem_servidor(*a, **k):
        raise TimeoutError("servidor dormindo")
    monkeypatch.setenv("MLFLOW_PUBLIC_URL", "http://mlflow.teste")
    monkeypatch.setattr(M, "_post", sem_servidor)
    M.buscar_run.clear()
    at = abrir("mock")
    assert not at.exception, [e.value for e in at.exception]
    assert "Rastreio no MLflow" in [s.value for s in at.subheader]
    assert any("MLflow sem resposta" in (i.proto.title or "") for i in at.info)          # degrada com aviso, sem quebrar a pagina
    assert at.metric                                                                      # o resto da pagina segue funcionando
