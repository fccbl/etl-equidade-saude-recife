"""Contas de demonstracao (usuario e senha, sem Google). Usa a conta dona do banco, como src/db/usuarios.py.

    python -m src.db.acesso_demo criar <usuario> --papel super_admin --dias 7 --por <email do super admin> --senha-em <arquivo>
    python -m src.db.acesso_demo desativar <usuario> --por <email do super admin>
    python -m src.db.acesso_demo listar

A senha gerada vai so para o arquivo de --senha-em (nunca para a tela). Criar de novo um usuario que ja existe troca a
senha, renova a validade e encerra a sessao aberta. Toda criacao e desativacao fica em app.log_usuario.
"""
import argparse
import sys
from pathlib import Path

from sqlalchemy import text

from src.core import acesso_demo as D
from src.core.datasource import obter_engine
from src.core.papeis import PAPEIS


def _exigir_super_admin(con, por: str) -> str:
    por = (por or "").strip().lower()
    ok = not D.e_demo(por) and con.execute(text("SELECT 1 FROM app.usuario_papel WHERE lower(email) = :e AND ativo AND papel = 'super_admin'"),
                     {"e": por}).first()
    if not ok:
        raise PermissionError("Somente um super administrador ativo pode criar ou desativar contas de demonstração.")
    return por


def _papel_atual(con, email: str):
    return con.execute(text("SELECT papel, ativo FROM app.usuario_papel WHERE email = :e"), {"e": email}).first()


def criar(usuario: str, papel: str, dias: int, por: str, engine=None) -> str:
    """Cria (ou recria) a conta e devolve a senha nova."""
    usuario, email = D.normalizar_usuario(usuario), D.email_interno(usuario)
    if papel not in PAPEIS:
        raise ValueError(f"Papel inválido: {papel!r}. Use um de {PAPEIS}")
    if not 1 <= dias <= 30:
        raise ValueError("A validade deve ser de 1 a 30 dias.")
    senha, sal = D.gerar_senha(), D.novo_sal()
    with (engine or obter_engine("api")).begin() as con:
        por = _exigir_super_admin(con, por)
        anterior = _papel_atual(con, email)
        con.execute(text("""
            INSERT INTO app.acesso_demo (usuario, email_interno, sal, senha_hash, valido_ate, criado_por)
            VALUES (:u, :e, :s, :h, now() + make_interval(days => :d), :p)
            ON CONFLICT (usuario) DO UPDATE SET sal = EXCLUDED.sal, senha_hash = EXCLUDED.senha_hash,
                valido_ate = EXCLUDED.valido_ate, ativo = true, sessao_hash = NULL, sessao_em = NULL, falhas = 0,
                bloqueado_ate = NULL, criado_por = EXCLUDED.criado_por"""),
            {"u": usuario, "e": email, "s": sal, "h": D.hash_guardado(senha, sal), "d": dias, "p": por})
        con.execute(text("INSERT INTO app.usuario_papel (email, papel, ativo) VALUES (:e, :p, true) "
                         "ON CONFLICT (email) DO UPDATE SET papel = EXCLUDED.papel, ativo = true"), {"e": email, "p": papel})
        con.execute(text("INSERT INTO app.log_usuario (admin_email, alvo_email, papel_anterior, ativo_anterior, papel_novo, ativo_novo) "
                         "VALUES (:a, :e, :pa, :aa, :p, true)"),
                    {"a": por, "e": email, "pa": anterior[0] if anterior else None, "aa": anterior[1] if anterior else None, "p": papel})
    return senha


def desativar(usuario: str, por: str, engine=None) -> bool:
    usuario, email = D.normalizar_usuario(usuario), D.email_interno(usuario)
    with (engine or obter_engine("api")).begin() as con:
        por = _exigir_super_admin(con, por)
        anterior = _papel_atual(con, email)
        achou = con.execute(text("UPDATE app.acesso_demo SET ativo = false, sessao_hash = NULL WHERE usuario = :u"),
                            {"u": usuario}).rowcount > 0
        if anterior:
            con.execute(text("UPDATE app.usuario_papel SET ativo = false WHERE email = :e"), {"e": email})
            con.execute(text("INSERT INTO app.log_usuario (admin_email, alvo_email, papel_anterior, ativo_anterior, papel_novo, ativo_novo) "
                             "VALUES (:a, :e, :p, :at, :p, false)"), {"a": por, "e": email, "p": anterior[0], "at": anterior[1]})
    return achou


def listar(engine=None) -> list[dict]:
    with (engine or obter_engine("api")).connect() as con:
        return [dict(r) for r in con.execute(text("""
            SELECT d.usuario, u.papel, d.ativo AND coalesce(u.ativo, false) AS ativo, d.valido_ate, d.sessao_em,
                   d.valido_ate > now() AS dentro_da_validade
            FROM app.acesso_demo d LEFT JOIN app.usuario_papel u ON u.email = d.email_interno ORDER BY d.usuario""")).mappings()]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comando", required=True)
    c = sub.add_parser("criar")
    c.add_argument("usuario")
    c.add_argument("--papel", default="analista")
    c.add_argument("--dias", type=int, default=7)
    c.add_argument("--por", required=True)
    c.add_argument("--senha-em", required=True, type=Path)
    d = sub.add_parser("desativar")
    d.add_argument("usuario")
    d.add_argument("--por", required=True)
    sub.add_parser("listar")
    a = ap.parse_args()
    if a.comando == "criar":
        a.senha_em.write_text(criar(a.usuario, a.papel, a.dias, a.por) + "\n", encoding="utf-8")
        print(f"conta {D.normalizar_usuario(a.usuario)} criada como {a.papel} por {a.dias} dias; senha gravada em {a.senha_em}")
    elif a.comando == "desativar":
        print("desativada" if desativar(a.usuario, a.por) else "usuario nao encontrado")
    else:
        for u in listar():
            print(f"{u['usuario']:20} {u['papel'] or '-':12} {'ativa' if u['ativo'] and u['dentro_da_validade'] else 'INATIVA'}"
                  f"  valida ate {u['valido_ate']:%d/%m/%Y %H:%M}  ultimo login {u['sessao_em'] or '-'}")
        sys.exit(0)
