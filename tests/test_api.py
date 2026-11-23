"""API /v1: autenticacao, fontes, supressao de contagens pequenas e chaves. Os testes de banco usam o banco de TESTE."""
import os
import subprocess
import sys

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from src.api import app as modulo_app
from src.api import chaves, consultas
from src.core.datasource import obter_engine

banco = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")


@pytest.fixture()
def cliente(monkeypatch):
    """Cliente com a chave 'boa' valida e consultas falsas (sem banco)."""
    monkeypatch.setattr(modulo_app, "obter_engine", lambda *a, **k: None)
    monkeypatch.setattr(chaves, "validar", lambda eng, k: ["leitura"] if k == "eqd_aaaa_boa" else ["outro"] if k == "eqd_bbbb_sem" else None)
    monkeypatch.setattr(modulo_app, "fontes_habilitadas", lambda: ["api", "pec"])
    monkeypatch.setattr(modulo_app, "fonte_padrao", lambda: "api")
    monkeypatch.setattr(consultas, "fonte_info", lambda f: {"fonte": f, "sintetico": False})
    monkeypatch.setattr(consultas, "territorio", lambda f: {"unidades": 3})
    monkeypatch.setattr(consultas, "risco", lambda f: None)
    return TestClient(modulo_app.app)


BOA = {"X-API-Key": "eqd_aaaa_boa"}


def test_saude_e_aberto(cliente):
    assert cliente.get("/v1/saude").json()["status"] == "ok"


def test_sem_chave_ou_chave_errada_401(cliente):
    assert cliente.get("/v1/territorio").status_code == 401
    assert cliente.get("/v1/territorio", headers={"X-API-Key": "lixo"}).status_code == 401


def test_chave_sem_escopo_de_leitura_403(cliente):
    assert cliente.get("/v1/territorio", headers={"X-API-Key": "eqd_bbbb_sem"}).status_code == 403


def test_leitura_com_chave_valida_usa_fonte_padrao(cliente):
    r = cliente.get("/v1/territorio", headers=BOA)
    assert r.status_code == 200 and r.json() == {"fonte": "api", "sintetico": False, "unidades": 3}


def test_fonte_desabilitada_404(cliente):
    r = cliente.get("/v1/territorio", params={"fonte": "mock"}, headers=BOA)
    assert r.status_code == 404 and "mock" in r.json()["detail"]


def test_risco_sem_execucao_404(cliente):
    assert cliente.get("/v1/risco", headers=BOA).status_code == 404


def test_supressao_de_contagem_pequena():
    df = pd.DataFrame({"atendimentos": [5, 500], "p": [80.0, 70.0]})
    s = consultas.suprimir(df, "atendimentos", ["p"], minimo=10)
    assert s["suprimido"].tolist() == [True, False]
    assert s["p"].tolist()[1] == 70.0 and pd.isna(s["p"].tolist()[0])
    assert consultas.registros(s)[0]["p"] is None


def test_api_nao_depende_do_mock():
    """A API precisa subir na versao final, sem src.mock_service."""
    codigo = "import sys, src.api.app; sys.exit(1 if any(m.startswith('src.mock_service') for m in sys.modules) else 0)"
    assert subprocess.run([sys.executable, "-c", codigo]).returncode == 0


@banco
def test_chaves_ciclo_completo():
    leitura, imp = obter_engine("api", "v2_leitura"), obter_engine("api", "v2_importador")
    chave = chaves.criar(imp, "teste-ci", "ci@exemplo.invalid")
    prefixo = chave.split("_")[1]
    try:
        assert chaves.validar(leitura, chave) == ["leitura"]
        assert chaves.validar(leitura, chave + "x") is None
        assert chaves.validar(leitura, f"eqd_{prefixo}_outro") is None
        assert prefixo in [k["prefixo"] for k in chaves.listar(imp)]
        assert chaves.revogar(imp, prefixo) is True
        assert chaves.validar(leitura, chave) is None
    finally:
        with obter_engine("api").begin() as con:
            con.execute(text("DELETE FROM app.api_chave WHERE prefixo = :p"), {"p": prefixo})


@banco
def test_chaves_nao_guardam_a_chave_em_texto():
    imp = obter_engine("api", "v2_importador")
    chave = chaves.criar(imp, "teste-hash", "ci@exemplo.invalid")
    prefixo = chave.split("_")[1]
    try:
        with obter_engine("api").connect() as con:
            h = con.execute(text("SELECT hash FROM app.api_chave WHERE prefixo = :p"), {"p": prefixo}).scalar()
        assert h != chave and chave.split("_", 2)[2] not in h
    finally:
        with obter_engine("api").begin() as con:
            con.execute(text("DELETE FROM app.api_chave WHERE prefixo = :p"), {"p": prefixo})


@banco
def test_endpoints_de_dados_com_chave_real():
    imp = obter_engine("api", "v2_importador")
    chave = chaves.criar(imp, "teste-e2e", "ci@exemplo.invalid")
    try:
        c = TestClient(modulo_app.app)
        h = {"X-API-Key": chave}
        for rota in ("/v1/fontes", "/v1/territorio", "/v1/resumo", "/v1/distritos", "/v1/equipes", "/v1/atualizacoes"):
            r = c.get(rota, headers=h)
            assert r.status_code == 200, (rota, r.text)
        assert all("suprimido" in d for d in c.get("/v1/distritos", headers=h).json()["distritos"])
    finally:
        with obter_engine("api").begin() as con:
            con.execute(text("DELETE FROM app.api_chave WHERE prefixo = :p"), {"p": chave.split("_")[1]})
