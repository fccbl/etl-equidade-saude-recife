"""Papeis de usuario e o que cada um pode fazer. E o UNICO lugar onde isso e definido: para criar um papel novo, acrescente
aqui e na migracao do CHECK de app.usuario_papel; o resto do codigo pergunta `pode(papel, ...)` em vez de comparar texto.

- analista:    so consulta (as telas do painel).
- admin:       gerente; faz a importacao dos dados. Sem a parte tecnica e sem gerenciar usuarios.
- super_admin: tudo do admin, mais as paginas tecnicas, a gestao dos dados e o cadastro de usuarios.
"""
SUPER_ADMIN = "super_admin"
ADMIN = "admin"
ANALISTA = "analista"
PAPEIS = (ANALISTA, ADMIN, SUPER_ADMIN)

IMPORTAR_DADOS = "importar_dados"
GERENCIAR_USUARIOS = "gerenciar_usuarios"
GERENCIAR_DADOS = "gerenciar_dados"            # pagina Gestao de dados (CRUD, procedimentos, triggers)
VER_TECNICO = "ver_tecnico"                    # Modo tecnico: estatistica, SQL, validacao...
PERMISSOES: dict[str, frozenset[str]] = {
    ANALISTA: frozenset(),
    ADMIN: frozenset({IMPORTAR_DADOS}),
    SUPER_ADMIN: frozenset({IMPORTAR_DADOS, GERENCIAR_USUARIOS, GERENCIAR_DADOS, VER_TECNICO}),
}
# A conta de demonstracao (usuario e senha, migracao 020) faz tudo do papel dela, menos criar ou alterar contas: um
# usuario cadastrado por ela continuaria valendo depois que a conta vencesse. O banco recusa de novo (migracao 021).
NEGADO_NA_DEMO = frozenset({GERENCIAR_USUARIOS})
ROTULOS = {ANALISTA: "Analista", ADMIN: "Admin", SUPER_ADMIN: "Super Admin"}


def pode(papel: str | None, permissao: str, demo: bool = False) -> bool:
    if demo and permissao in NEGADO_NA_DEMO:
        return False
    return permissao in PERMISSOES.get(papel or "", frozenset())
