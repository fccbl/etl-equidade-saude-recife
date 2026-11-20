"""Testa o endpoint do mock sem banco (equipes injetadas)."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.mock_service.api import app, equipes_esf


@pytest.fixture(scope="module")
def cliente():
    equipes = pd.DataFrame({
        "codigo_equipe": [f"{i:010d}" for i in range(40)],
        "cnes_unidade": [f"{i // 3:07d}" for i in range(40)],
        "distrito_sanitario_codigo": [f"{(i % 8) + 1:02d}" for i in range(40)],
    })
    app.dependency_overrides[equipes_esf] = lambda: equipes
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_cenarios(cliente):
    nomes = [c["nome"] for c in cliente.get("/mock/v1/cenarios").json()]
    assert {"base", "anomalia_d03", "equipe_com_salto", "baixa_adesao_acs"} <= set(nomes)


def test_atendimentos_paginado_e_marcado_como_sintetico(cliente):
    r = cliente.get("/mock/v1/atendimentos", params={"limite": 50, "seed": 1})
    assert r.status_code == 200 and len(r.json()) == 50
    assert r.headers["x-sintetico"] == "true" and r.headers["x-seed"] == "1"
    assert "_rnd_nascimento" not in r.json()[0]
    r2 = cliente.get("/mock/v1/atendimentos", params={"limite": 50, "seed": 1, "deslocamento": 50})
    assert r.json()[0]["id_atendimento"] != r2.json()[0]["id_atendimento"]


def test_mesma_semente_mesmo_resultado(cliente):
    a = cliente.get("/mock/v1/atendimentos", params={"limite": 20, "seed": 5}).json()
    b = cliente.get("/mock/v1/atendimentos", params={"limite": 20, "seed": 5}).json()
    assert a == b


def test_cenario_invalido(cliente):
    assert cliente.get("/mock/v1/atendimentos", params={"cenario": "x"}).status_code == 422


def test_parametros_expoem_hipoteses(cliente):
    p = cliente.get("/mock/v1/parametros").json()
    assert "H9" in p["hipoteses"] and "Travesti" in p["probs_genero"]
