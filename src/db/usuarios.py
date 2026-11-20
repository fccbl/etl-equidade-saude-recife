"""Cadastro de usuarios autorizados (app.usuario_papel). Usa a conta dona do banco (so voce, localmente, a tem).

    python -m src.db.usuarios listar
    python -m src.db.usuarios adicionar fulano@instituicao.org gerente      # ou analista
    python -m src.db.usuarios desativar fulano@instituicao.org

Quem nao esta nesta tabela (ou esta inativo) nao entra no app em producao.
"""
import re
import sys

from sqlalchemy import text

from src.core.datasource import obter_engine

PAPEIS = ("analista", "gerente")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def listar() -> list[dict]:
    with obter_engine("api").connect() as con:
        return [dict(r) for r in con.execute(text("SELECT email, papel, ativo, criado_em FROM app.usuario_papel ORDER BY papel, email")).mappings()]


def adicionar(email: str, papel: str) -> None:
    email = email.strip().lower()
    if not EMAIL.match(email):
        raise ValueError(f"E-mail invalido: {email!r}")
    if papel not in PAPEIS:
        raise ValueError(f"Papel invalido: {papel!r}. Use um de {PAPEIS}")
    with obter_engine("api").begin() as con:
        con.execute(text("INSERT INTO app.usuario_papel (email, papel, ativo) VALUES (:e, :p, true) "
                         "ON CONFLICT (email) DO UPDATE SET papel = EXCLUDED.papel, ativo = true"), {"e": email, "p": papel})


def desativar(email: str) -> bool:
    with obter_engine("api").begin() as con:
        return con.execute(text("UPDATE app.usuario_papel SET ativo = false WHERE lower(email) = lower(:e)"), {"e": email.strip()}).rowcount > 0


if __name__ == "__main__":
    comando = sys.argv[1] if len(sys.argv) > 1 else ""
    if comando == "listar":
        for u in listar():
            print(f"{u['email']:40} {u['papel']:9} {'ativo' if u['ativo'] else 'INATIVO'}")
        print(f"{len(listar())} usuario(s)")
    elif comando == "adicionar" and len(sys.argv) == 4:
        adicionar(sys.argv[2], sys.argv[3])
        print(f"{sys.argv[2].lower()} cadastrado como {sys.argv[3]}")
    elif comando == "desativar" and len(sys.argv) == 3:
        print("desativado" if desativar(sys.argv[2]) else "e-mail nao encontrado")
    else:
        sys.exit(__doc__)
