"""scripts/gerar_secrets.py: variaveis de ambiente -> bloco [auth] do secrets.toml."""
import importlib.util
import tomllib
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("gerar_secrets", Path(__file__).resolve().parents[1] / "scripts" / "gerar_secrets.py")
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
ENV = {"EQUIDADOS_AUTH_REDIRECT_URI": "https://app.onrender.com/oauth2callback", "EQUIDADOS_AUTH_COOKIE_SECRET": 'a"b\c',
       "EQUIDADOS_AUTH_CLIENT_ID": "id.apps.googleusercontent.com", "EQUIDADOS_AUTH_CLIENT_SECRET": "s3",
       "EQUIDADOS_AUTH_SERVER_METADATA_URL": "https://accounts.google.com/.well-known/openid-configuration"}


def test_gera_toml_valido_mesmo_com_aspas_e_barras():
    auth = tomllib.loads(G.gerar(ENV))["auth"]
    assert auth["cookie_secret"] == 'a"b\c' and auth["client_id"] == ENV["EQUIDADOS_AUTH_CLIENT_ID"]


def test_sem_client_id_nao_gera():
    assert G.gerar({}) is None


def test_variavel_faltando_falha_com_nome_claro():
    parcial = {k: v for k, v in ENV.items() if k != "EQUIDADOS_AUTH_CLIENT_SECRET"}
    with pytest.raises(SystemExit, match="EQUIDADOS_AUTH_CLIENT_SECRET"):
        G.gerar(parcial)
