"""Configuracao por ambiente, separacao de logins de banco e portao de login em producao."""
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.core import config
from src.core.datasource import obter_engine

ENTRADA = Path(__file__).resolve().parents[1] / "streamlit_app.py"
VARIAVEIS = ["EQUIDADOS_AMBIENTE", "EQUIDADOS_MODO_DEV", "NEON_DATABASE_URL", "NEON_DATABASE_URL_LEITURA", "NEON_DATABASE_URL_IMPORTADOR"]


@pytest.fixture()
def ambiente_limpo(monkeypatch):
    """Zera as variaveis de configuracao (o .env foi carregado no import) para testar cada combinacao."""
    for v in VARIAVEIS:
        monkeypatch.delenv(v, raising=False)
    obter_engine.cache_clear()
    yield monkeypatch
    obter_engine.cache_clear()


def test_desenvolvimento_usa_a_url_do_dono_quando_nao_ha_login_dedicado(ambiente_limpo):
    ambiente_limpo.setenv("NEON_DATABASE_URL", "postgresql://dono@h/db")
    assert config.database_url() == config.database_url("v2_leitura") == "postgresql://dono@h/db"
    assert not config.usa_login_dedicado("v2_leitura")           # entao o engine usara SET ROLE


def test_login_dedicado_tem_prioridade_sobre_o_dono(ambiente_limpo):
    ambiente_limpo.setenv("NEON_DATABASE_URL", "postgresql://dono@h/db")
    ambiente_limpo.setenv("NEON_DATABASE_URL_LEITURA", "postgresql://leitor@h/db")
    assert config.database_url("v2_leitura") == "postgresql://leitor@h/db" and config.usa_login_dedicado("v2_leitura")
    assert config.database_url("v2_importador") == "postgresql://dono@h/db"         # importador ainda sem login dedicado (dev)
    assert config.database_url() == "postgresql://dono@h/db"                         # scripts/jobs continuam com o dono


def test_producao_nunca_cai_na_conta_dona(ambiente_limpo):
    ambiente_limpo.setenv("EQUIDADOS_AMBIENTE", "producao")
    ambiente_limpo.setenv("NEON_DATABASE_URL", "postgresql://dono@h/db")
    with pytest.raises(RuntimeError, match="NEON_DATABASE_URL_LEITURA"):
        config.database_url("v2_leitura")
    with pytest.raises(RuntimeError, match="NEON_DATABASE_URL_IMPORTADOR"):
        config.database_url("v2_importador")


def test_validar_ambiente_recusa_configuracoes_inseguras(ambiente_limpo):
    config.validar_ambiente()                                    # desenvolvimento: tudo permitido
    ambiente_limpo.setenv("EQUIDADOS_AMBIENTE", "producao")
    config.validar_ambiente()                                    # producao limpa: ok
    ambiente_limpo.setenv("NEON_DATABASE_URL", "postgresql://dono@h/db")
    with pytest.raises(RuntimeError, match="DONO"):
        config.validar_ambiente()
    ambiente_limpo.delenv("NEON_DATABASE_URL")
    ambiente_limpo.setenv("EQUIDADOS_MODO_DEV", "1")
    with pytest.raises(RuntimeError, match="MODO_DEV"):
        config.validar_ambiente()


def test_modo_dev_nunca_vale_em_producao(ambiente_limpo):
    ambiente_limpo.setenv("EQUIDADOS_MODO_DEV", "1")
    assert config.modo_dev() is True
    ambiente_limpo.setenv("EQUIDADOS_AMBIENTE", "producao")
    assert config.modo_dev() is False


def test_ambiente_aceita_variacao_de_caixa(ambiente_limpo):
    ambiente_limpo.setenv("EQUIDADOS_AMBIENTE", " Producao ")
    assert config.em_producao()


def test_papeis_invalidos_sao_recusados():
    with pytest.raises(ValueError):
        obter_engine("mock", "v2_owner")                         # nao se pode pedir o dono como "papel"
    with pytest.raises(ValueError):
        obter_engine("nao_existe")


# ---------------------------------------------------------------- portao de login (AppTest)
@pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL_LEITURA"), reason="sem login dedicado de leitura")
def test_producao_sem_login_mostra_so_a_tela_de_entrada(ambiente_limpo, monkeypatch):
    leitura = os.environ.get("NEON_DATABASE_URL_LEITURA")        # ja removida pelo fixture: recarrega a partir do .env
    from dotenv import dotenv_values
    valores = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    monkeypatch.setenv("NEON_DATABASE_URL_LEITURA", valores["NEON_DATABASE_URL_LEITURA"])
    monkeypatch.setenv("NEON_DATABASE_URL_IMPORTADOR", valores["NEON_DATABASE_URL_IMPORTADOR"])
    monkeypatch.setenv("EQUIDADOS_AMBIENTE", "producao")
    at = AppTest.from_file(str(ENTRADA), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("Acesso restrito" in (i.proto.title or "") for i in at.info)
    # "Entrar na demonstracao" so aparece quando ha conta de demonstracao ativa no banco (migracao 020)
    assert [b.label for b in at.button] in (["Entrar"], ["Entrar", "Entrar na demonstração"])
    assert not at.metric and not at.get("segmented_control")     # nenhuma pagina e nem o seletor de fonte antes do login


def test_producao_com_conta_dona_nao_inicia(ambiente_limpo, monkeypatch):
    monkeypatch.setenv("EQUIDADOS_AMBIENTE", "producao")
    monkeypatch.setenv("NEON_DATABASE_URL", "postgresql://dono@h/db")
    at = AppTest.from_file(str(ENTRADA), default_timeout=60).run()
    assert any("Configuração insegura" in (e.proto.title or "") for e in at.error)
    assert not at.metric


def test_producao_com_modo_dev_nao_inicia(ambiente_limpo, monkeypatch):
    monkeypatch.setenv("EQUIDADOS_AMBIENTE", "producao")
    monkeypatch.setenv("EQUIDADOS_MODO_DEV", "1")
    at = AppTest.from_file(str(ENTRADA), default_timeout=60).run()
    assert any("Configuração insegura" in (e.proto.title or "") for e in at.error)


# ---- fontes configuraveis (versao final sem dados sinteticos) ----
import pytest as _pytest  # noqa: E402

from src.core import config as _cfg  # noqa: E402


def test_fontes_padrao_sao_todas_e_a_padrao_e_o_mock(monkeypatch):
    for v in ("EQUIDADOS_FONTES", "EQUIDADOS_FONTE_PADRAO"):
        monkeypatch.delenv(v, raising=False)
    assert _cfg.fontes_habilitadas() == ["api", "mock", "pec"] and _cfg.fonte_padrao() == "mock"


def test_versao_final_sem_mock(monkeypatch):
    monkeypatch.setenv("EQUIDADOS_FONTES", " PEC , api,pec ")                    # caixa, espacos e repeticao nao importam
    monkeypatch.delenv("EQUIDADOS_FONTE_PADRAO", raising=False)
    assert _cfg.fontes_habilitadas() == ["api", "pec"] and _cfg.fonte_padrao() == "api"
    monkeypatch.setenv("EQUIDADOS_FONTE_PADRAO", "pec")
    assert _cfg.fonte_padrao() == "pec"


@_pytest.mark.parametrize("fontes, padrao", [("api,xyz", None), (",", None), ("api,pec", "mock")])
def test_configuracao_invalida_falha_cedo(monkeypatch, fontes, padrao):
    monkeypatch.setenv("EQUIDADOS_FONTES", fontes)
    monkeypatch.delenv("EQUIDADOS_FONTE_PADRAO", raising=False)
    if padrao:
        monkeypatch.setenv("EQUIDADOS_FONTE_PADRAO", padrao)
    with _pytest.raises(RuntimeError):
        _cfg.validar_ambiente()


@_pytest.mark.parametrize("valor, esperado", [(None, True), ("1", True), ("0", False), ("false", False), ("Não", False)])
def test_modulo_academico(monkeypatch, valor, esperado):
    monkeypatch.delenv("EQUIDADOS_MODULO_ACADEMICO", raising=False)
    if valor is not None:
        monkeypatch.setenv("EQUIDADOS_MODULO_ACADEMICO", valor)
    assert _cfg.modulo_academico() is esperado
