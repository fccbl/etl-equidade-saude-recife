"""Importacao pela API (POST /v1/lotes e derivados): autenticacao por escopo, traducao de erros e fluxo de ponta a ponta."""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from src.api import app as modulo_app
from src.api import chaves
from src.core.datasource import obter_engine
from src.importer import servico as importador

banco = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")

CRED = {"eqd_iiii_imp": {"escopos": ["leitura", "importar"], "usuario_email": "admin@exemplo.invalid"},
        "eqd_llll_so": {"escopos": ["leitura"], "usuario_email": None},
        "eqd_oooo_so": {"escopos": ["importar"], "usuario_email": "admin@exemplo.invalid"}}
IMP = {"X-API-Key": "eqd_iiii_imp"}


@pytest.fixture()
def cliente(monkeypatch):
    monkeypatch.setattr(modulo_app, "obter_engine", lambda *a, **k: object())
    monkeypatch.setattr(chaves, "credencial", lambda eng, k: CRED.get(k))
    monkeypatch.setattr(modulo_app, "fontes_habilitadas", lambda: ["api", "pec"])
    monkeypatch.setattr(modulo_app, "fonte_padrao", lambda: "api")
    return TestClient(modulo_app.app)


def _enviar(c, headers=IMP, conteudo=b"a,b\n1,2\n"):
    return c.post("/v1/lotes", headers=headers, files={"arquivo": ("lote.csv", conteudo, "text/csv")})


def test_lotes_exigem_chave_com_escopo_importar(cliente):
    assert cliente.get("/v1/lotes").status_code == 401
    assert cliente.get("/v1/lotes", headers={"X-API-Key": "lixo"}).status_code == 401
    assert cliente.get("/v1/lotes", headers={"X-API-Key": "eqd_llll_so"}).status_code == 403
    assert _enviar(cliente, {"X-API-Key": "eqd_llll_so"}).status_code == 403


def test_chave_so_de_importacao_nao_le_os_dados(cliente):
    assert cliente.get("/v1/territorio", headers={"X-API-Key": "eqd_oooo_so"}).status_code == 403


def test_enviar_lote_traduz_o_resultado_em_codigos_http(cliente, monkeypatch):
    chamado = {}
    resposta = [{"id_lote": 7, "status": "validado", "ok": True, "duplicado": False, "total_linhas": 2}]

    def falso(engine, conteudo, nome, usuario):
        chamado.update(conteudo=conteudo, nome=nome, usuario=usuario)
        return resposta[0]

    monkeypatch.setattr(importador, "receber_arquivo", falso)
    r = _enviar(cliente)
    assert r.status_code == 201 and r.json()["id_lote"] == 7
    assert chamado == {"conteudo": b"a,b\n1,2\n", "nome": "lote.csv", "usuario": "admin@exemplo.invalid"}   # age em nome do admin da chave
    resposta[0] = {"id_lote": 8, "status": "rejeitado", "ok": False, "duplicado": False, "total_erros": 3, "erros": []}
    assert _enviar(cliente).status_code == 422
    resposta[0] = {"id_lote": 7, "status": "validado", "ok": False, "duplicado": True, "mensagem": "ja recebido"}
    assert _enviar(cliente).status_code == 409


def test_erros_do_servico_viram_403_e_409(cliente, monkeypatch):
    def negar(*a, **k):
        raise importador.PermissaoNegada("Somente administradores ativos podem importar dados.")

    def conflito(*a, **k):
        raise importador.LoteInvalido("O lote 3 nao esta pronto para publicar")

    monkeypatch.setattr(importador, "receber_arquivo", negar)
    assert _enviar(cliente).status_code == 403
    monkeypatch.setattr(importador, "publicar_lote", conflito)
    r = cliente.post("/v1/lotes/3/publicar", headers=IMP)
    assert r.status_code == 409 and "nao esta pronto" in r.json()["detail"]
    monkeypatch.setattr(importador, "descartar_lote", conflito)
    assert cliente.delete("/v1/lotes/3", headers=IMP).status_code == 409


def test_publicar_reverter_descartar_listar(cliente, monkeypatch):
    monkeypatch.setattr(importador, "publicar_lote", lambda e, i, u: {"id_lote": i, "status": "publicado", "atendimentos": 5})
    monkeypatch.setattr(importador, "reverter_lote", lambda e, i, u: None)
    monkeypatch.setattr(importador, "descartar_lote", lambda e, i, u: None)
    monkeypatch.setattr(importador, "listar_lotes", lambda e, n: [{"id_lote": 1, "status": "publicado"}])
    assert cliente.post("/v1/lotes/9/publicar", headers=IMP).json() == {"id_lote": 9, "status": "publicado", "atendimentos": 5}
    assert cliente.post("/v1/lotes/9/reverter", headers=IMP).status_code == 204
    assert cliente.delete("/v1/lotes/9", headers=IMP).status_code == 204
    assert cliente.get("/v1/lotes", headers=IMP).json() == [{"id_lote": 1, "status": "publicado"}]


def test_arquivo_grande_demais_413(cliente, monkeypatch):
    monkeypatch.setattr(modulo_app, "MAX_ARQUIVO_BYTES", 10)
    assert _enviar(cliente, conteudo=b"x" * 50).status_code == 413


def test_importacao_indisponivel_sem_a_fonte_pec_404(cliente, monkeypatch):
    monkeypatch.setattr(modulo_app, "fontes_habilitadas", lambda: ["api"])
    assert cliente.get("/v1/lotes", headers=IMP).status_code == 404


def test_chave_de_importacao_exige_o_email_do_administrador():
    with pytest.raises(ValueError, match="usuario_email"):
        chaves.criar(None, "carga", "x@exemplo.invalid", ("leitura", "importar"))
    with pytest.raises(ValueError, match="Escopos validos"):
        chaves.criar(None, "carga", "x@exemplo.invalid", ("admin",))


@banco
def test_importacao_pela_api_de_ponta_a_ponta():
    import pandas as pd

    from src.mock_service.amostra import gerar_csv_sintetico
    from tests.test_importador_servico import _limpar

    admin, analista = "api.teste@exemplo.invalid", "analista.api.teste@exemplo.invalid"
    dono, imp = obter_engine("api"), obter_engine("api", "v2_importador")
    dono_pec = obter_engine("pec")          # os lotes publicados vivem no schema pec: a limpeza precisa dele
    _limpar(dono_pec)
    with dono.begin() as c:
        c.execute(text("INSERT INTO app.usuario_papel (email, papel) VALUES (:a, 'admin'), (:n, 'analista')"), {"a": admin, "n": analista})
        equipes = pd.read_sql(text("SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM v_equipes "
                                   "WHERE tipo_equipe = 'ESF - EQUIPE DE SAUDE DA FAMILIA' AND data_desativacao IS NULL "
                                   "AND distrito_sanitario_codigo IS NOT NULL"), c)
    k_admin = chaves.criar(imp, "teste-importacao", admin, ("leitura", "importar"), admin)
    k_analista = chaves.criar(imp, "teste-importacao-analista", admin, ("leitura", "importar"), analista)
    try:
        c = TestClient(modulo_app.app)
        h, ha = {"X-API-Key": k_admin}, {"X-API-Key": k_analista}
        csv = gerar_csv_sintetico(equipes, 60, 5, "APIT")

        def envia(dados, cab):
            return c.post("/v1/lotes", headers=cab, files={"arquivo": ("apit.csv", dados, "text/csv")})

        assert envia(csv, ha).status_code == 403                       # chave valida, mas o usuario nao e admin
        rej = envia(b"coluna_errada\n1\n", h)
        assert rej.status_code == 422 and rej.json()["status"] == "rejeitado"
        ok = envia(csv, h)
        assert ok.status_code == 201 and ok.json()["status"] == "validado" and ok.json()["total_linhas"] == 60
        assert envia(csv, h).status_code == 409                        # o mesmo arquivo nao entra duas vezes
        id_lote = ok.json()["id_lote"]
        assert c.post(f"/v1/lotes/{id_lote}/publicar", headers=h).json()["atendimentos"] == 60
        assert id_lote in [x["id_lote"] for x in c.get("/v1/lotes", headers=h).json()]
        assert c.post(f"/v1/lotes/{id_lote}/reverter", headers=h).status_code == 204
        assert c.post(f"/v1/lotes/{id_lote}/reverter", headers=h).status_code == 409   # so lotes publicados se revertem
    finally:
        with dono.begin() as con:
            con.execute(text("DELETE FROM app.api_chave WHERE prefixo = ANY(:p)"),
                        {"p": [k_admin.split("_")[1], k_analista.split("_")[1]]})
        _limpar(dono_pec)
