"""Regras da conta de demonstracao (usuario e senha, sem Google; migracao 020).

- O usuario nao e e-mail. O papel vem de app.usuario_papel por um identificador interno no dominio reservado
  `.invalid` (RFC 2606): nunca e um endereco real, entao ninguem entra com ele pelo Google.
- A senha: o app envia o PBKDF2-SHA256 (sal proprio) e o banco guarda so o SHA-256 dele (migracao 021), entao o valor
  guardado nao serve para entrar. A comparacao e a sessao unica ficam no banco (app.fn_demo_entrar / fn_demo_sessao),
  e nenhum login da aplicacao le a tabela.
- A conta tem o acesso completo do papel dela (migracao 022); o que ela fizer em Usuarios fica em app.log_usuario.
"""
import hashlib
import re
import secrets
import string

DOMINIO = "equidados.invalid"
ITERACOES = 200_000
USUARIO = re.compile(r"^[a-z0-9][a-z0-9._-]{2,39}$")
_ALFABETO = string.ascii_letters + string.digits


class UsuarioDemoInvalido(ValueError):
    pass


def normalizar_usuario(usuario: str) -> str:
    u = (usuario or "").strip().lower()
    if not USUARIO.match(u):
        raise UsuarioDemoInvalido("Usuário inválido: use de 3 a 40 letras minúsculas, números, ponto, hífen ou sublinhado.")
    return u


def email_interno(usuario: str) -> str:
    return f"demo-{normalizar_usuario(usuario)}@{DOMINIO}"


def e_demo(email: str | None) -> bool:
    return bool(email) and email.lower().endswith("@" + DOMINIO)


def novo_sal() -> str:
    return secrets.token_hex(16)


def gerar_senha(tamanho: int = 16) -> str:
    """Senha aleatoria so com letras e numeros (facil de ditar e de copiar), com pelo menos um de cada tipo."""
    while True:
        s = "".join(secrets.choice(_ALFABETO) for _ in range(tamanho))
        if any(c.islower() for c in s) and any(c.isupper() for c in s) and any(c.isdigit() for c in s):
            return s


def hash_senha(senha: str, sal: str) -> str:
    """O que o app envia ao banco para conferir a senha."""
    return hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal.encode("utf-8"), ITERACOES).hex()


def hash_guardado(senha: str, sal: str) -> str:
    """O que o banco guarda: SHA-256 de hash_senha (igual ao que app.fn_demo_entrar calcula)."""
    return hashlib.sha256(hash_senha(senha, sal).encode("utf-8")).hexdigest()
