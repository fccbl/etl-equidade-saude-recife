"""Papeis de usuario e o que cada um pode fazer. E o UNICO lugar onde isso e definido: para criar um papel novo (ex.: um
"revisor" so de leitura de um distrito), acrescente aqui e na migracao do CHECK de app.usuario_papel; o resto do codigo
pergunta `pode(papel, ...)` em vez de comparar texto."""
ADMIN = "admin"
ANALISTA = "analista"
PAPEIS = (ANALISTA, ADMIN)

IMPORTAR_DADOS = "importar_dados"
GERENCIAR_USUARIOS = "gerenciar_usuarios"
PERMISSOES: dict[str, frozenset[str]] = {
    ANALISTA: frozenset(),                                          # so consulta
    ADMIN: frozenset({IMPORTAR_DADOS, GERENCIAR_USUARIOS}),
}


def pode(papel: str | None, permissao: str) -> bool:
    return permissao in PERMISSOES.get(papel or "", frozenset())
