"""Dashboard de ML offline (ml/dashboard/dashboard.py): abre sem banco, mostra metricas e previsoes e reage aos filtros."""
import json
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]
DASHBOARD = RAIZ / "ml/dashboard" / "dashboard.py"
RES = RAIZ / "ml" / "data" / "resultados"


def abrir() -> AppTest:
    return AppTest.from_file(str(DASHBOARD), default_timeout=120).run()


def _valor(at: AppTest, rotulo: str) -> str:
    return next(m.value for m in at.metric if m.label == rotulo)


def test_abre_sem_excecao_com_as_cinco_abas_e_o_aviso_de_dados_sinteticos():
    at = abrir()
    assert not at.exception, [e.value for e in at.exception]
    assert [t.label for t in at.tabs] == ["Previsões", "Modelos e métricas", "KPI justo", "Métricas do Projeto 3", "Sobre"]
    assert any("sintéticos" in w.body for w in at.warning)


def test_capacidade_de_apoio_muda_o_numero_de_equipes_em_risco_alto():
    at = abrir()
    total = len(pd.read_csv(RES / "previsao_proximo_mes.csv"))
    padrao = int(_valor(at, "Em risco alto (capacidade)"))
    assert padrao == pytest.approx(0.20 * total, abs=1)
    cap = next(s for s in at.slider if s.label.startswith("Capacidade"))
    cap.set_value(40).run()
    assert not at.exception
    assert int(_valor(at, "Em risco alto (capacidade)")) == pytest.approx(0.40 * total, abs=1)


def test_filtro_de_distrito_reduz_as_equipes_da_previsao():
    at = abrir()
    todas = _valor(at, "Equipes no filtro")
    d = next(m for m in at.multiselect if m.label == "Distrito")
    d.set_value(["06"]).run()
    assert not at.exception
    assert _valor(at, "Equipes no filtro") != todas and todas.endswith(str(len(pd.read_csv(RES / "previsao_proximo_mes.csv"))))


def test_resultados_pre_calculados_sao_coerentes():
    meta = json.loads((RES / "meta.json").read_text(encoding="utf-8"))
    hold = pd.read_csv(RES / "holdout.csv")
    assert hold.loc[hold["tipo"] == "escolhido", "modelo"].tolist() == [meta["escolhido"]]
    assert {"baseline", "modelo", "escolhido"} == set(hold["tipo"])
    kpi = pd.read_csv(RES / "kpi_equipes.csv", dtype={"equipe": str})
    assert kpi["equipe"].is_unique and set(kpi["situacao"]) <= {"abaixo do esperado", "dentro do esperado", "acima do esperado"}
    prev = pd.read_csv(RES / "previsao_proximo_mes.csv")
    assert prev["probabilidade"].between(0, 1).all() and prev["probabilidade"].is_monotonic_decreasing


def test_outras_abas_reagem_aos_controles():
    at = abrir()
    at.segmented_control[0].set_value("AUC precisão-revocação").run()
    assert not at.exception
    sit = next(m for m in at.multiselect if m.label == "Situação")
    sit.set_value(["abaixo do esperado"]).run()
    assert not at.exception
    assert int(_valor(at, "Acima do esperado")) == 0 and int(_valor(at, "Abaixo do esperado")) > 0
    assert not any(m.label == "Profissional" for m in at.multiselect)          # sem comparacao por profissional (H10)
    dist = next(m for m in at.multiselect if m.key == "p3_d")
    antes = _valor(at, "Atendimentos")
    dist.set_value([dist.options[0]]).run()
    assert not at.exception and _valor(at, "Atendimentos") != antes
