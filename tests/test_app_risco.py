"""Teste de fumaca da pagina de risco (ML). Le o banco da v2; requer uma execucao de ML gravada (python -m ml.executar)."""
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


def test_rastreio_no_mlflow_fica_na_area_tecnica_e_degrada_sem_servidor(monkeypatch):
    from src.app import mlflow_rastreio as M

    def sem_servidor(*a, **k):
        raise TimeoutError("servidor dormindo")
    monkeypatch.setenv("MLFLOW_PUBLIC_URL", "http://mlflow.teste")
    monkeypatch.setattr(M, "_post", sem_servidor)
    M.buscar_run.clear()
    risco = abrir("mock")
    assert not risco.exception and "Rastreio no MLflow" not in [s.value for s in risco.subheader]
    at = AppTest.from_file(str(PAGINA.with_name("rastreio_mlflow.py")), default_timeout=120)
    at.session_state["fonte"] = "mock"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("MLflow sem resposta" in (i.proto.title or "") for i in at.info)          # degrada com aviso, sem quebrar a pagina
    assert any(b.label == "Tentar de novo" for b in at.button)


def _metrica(at, rotulo, ultima=False):
    """Valor da metrica; `ultima` pega a ultima com o rotulo (a tela tem 'Equipes no filtro' na lista de risco e no KPI justo)."""
    achadas = [m for m in at.metric if m.label == rotulo]
    return (achadas[-1] if ultima else achadas[0]).value


def test_capacidade_de_apoio_muda_quantas_equipes_ficam_em_risco_alto():
    at = abrir("mock")
    total = int(_metrica(at, "Equipes no filtro").split(" de ")[1])
    for pct in (5, 20, 50):
        at.slider(key="risco_capacidade").set_value(pct).run()
        assert not at.exception, [e.value for e in at.exception]
        assert int(_metrica(at, "Em risco alto (capacidade)")) == -(-pct * total // 100)       # teto de pct% das equipes


def test_probabilidade_minima_e_somente_risco_alto_reduzem_a_lista():
    at = abrir("mock")
    total = int(_metrica(at, "Equipes no filtro").split(" de ")[0])
    at.slider(key="risco_prob_min").set_value(50).run()
    assert not at.exception, [e.value for e in at.exception]
    com_minimo = int(_metrica(at, "Equipes no filtro").split(" de ")[0])
    assert 0 < com_minimo < total
    at.slider(key="risco_prob_min").set_value(0).run()
    at.toggle(key="risco_alto").set_value(True).run()
    assert int(_metrica(at, "Equipes no filtro").split(" de ")[0]) == int(_metrica(at, "Em risco alto (capacidade)"))


def test_filtro_de_distrito_reduz_a_lista():
    at = abrir("mock")
    total = int(_metrica(at, "Equipes no filtro").split(" de ")[0])
    at.multiselect(key="risco_distrito").select(at.multiselect(key="risco_distrito").options[0]).run()
    assert not at.exception, [e.value for e in at.exception]
    assert 0 < int(_metrica(at, "Equipes no filtro").split(" de ")[0]) < total


@pytest.fixture(autouse=True, scope="module")
def execucao_completa():
    """A ultima execucao de ML precisa ter KPI justo (migracao 019) e controle negativo; o banco de teste pode ter so execucoes antigas."""
    from src.app import dados
    ex = dados.ml_execucao("mock")
    completa = (ex is not None and not dados.ml_kpi_justo("mock", int(ex["id_execucao"])).empty
                and (ex["metricas"] or {}).get("controle_negativo"))
    if not completa:
        from ml.executar import executar
        executar("mock", com_mlflow=False)                       # com controle negativo: a tela e os outros testes dependem dele
        dados.ml_execucao.clear()
        dados.ml_kpi_justo.clear()


def test_kpi_justo_aparece_na_tela_e_os_filtros_funcionam():
    at = abrir("mock")
    assert not at.exception, [e.value for e in at.exception]
    assert "KPI justo: preenchimento comparado com o esperado" in [s.value for s in at.subheader]
    atencao = int(_metrica(at, "Precisam de atenção"))
    esperado = int(_metrica(at, "Dentro do esperado"))
    total = int(_metrica(at, "Equipes no filtro", ultima=True).split(" de ")[1])
    assert atencao > 0 and esperado > 0 and atencao + esperado == total       # linguagem neutra: toda equipe cai numa das duas
    at.multiselect(key="kpi_situacao").select("precisa de atenção").run()
    assert not at.exception, [e.value for e in at.exception]
    assert int(_metrica(at, "Equipes no filtro", ultima=True).split(" de ")[0]) == atencao
    assert int(_metrica(at, "Dentro do esperado")) == 0
