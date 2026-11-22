"""Gera .streamlit/secrets.toml a partir de variaveis de ambiente, para hospedagens que so oferecem variaveis (Render, Cloud Run).

O st.login le o bloco [auth] do secrets.toml, nao do ambiente. Sem EQUIDADOS_AUTH_CLIENT_ID o arquivo nao e criado (modo sem login).
Variaveis: EQUIDADOS_AUTH_REDIRECT_URI, _COOKIE_SECRET, _CLIENT_ID, _CLIENT_SECRET, _SERVER_METADATA_URL.
"""
import json
import os
import sys
from pathlib import Path

CAMPOS = ("redirect_uri", "cookie_secret", "client_id", "client_secret", "server_metadata_url")


def gerar(env=os.environ) -> str | None:
    if not env.get("EQUIDADOS_AUTH_CLIENT_ID"):
        return None
    faltam = [c for c in CAMPOS if not env.get(f"EQUIDADOS_AUTH_{c.upper()}")]
    if faltam:
        raise SystemExit("Faltam variaveis de login: " + ", ".join(f"EQUIDADOS_AUTH_{c.upper()}" for c in faltam))
    linhas = [f"{c} = {json.dumps(env[f'EQUIDADOS_AUTH_{c.upper()}'])}" for c in CAMPOS]      # json.dumps = string TOML valida
    return "[auth]\n" + "\n".join(linhas) + "\n"


if __name__ == "__main__":
    texto = gerar()
    if texto is None:
        print("login nao configurado (sem EQUIDADOS_AUTH_CLIENT_ID): secrets.toml nao gerado", file=sys.stderr)
    else:
        destino = Path(sys.argv[1] if len(sys.argv) > 1 else ".streamlit/secrets.toml")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
        print(f"{destino} gerado com o bloco [auth]")
