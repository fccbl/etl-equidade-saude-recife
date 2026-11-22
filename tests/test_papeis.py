"""Papeis e permissoes (sem banco)."""
from src.app.acesso import Usuario
from src.core import papeis as P


def test_analista_so_consulta_e_admin_importa_e_gerencia():
    assert not P.pode(P.ANALISTA, P.IMPORTAR_DADOS) and not P.pode(P.ANALISTA, P.GERENCIAR_USUARIOS)
    assert P.pode(P.ADMIN, P.IMPORTAR_DADOS) and P.pode(P.ADMIN, P.GERENCIAR_USUARIOS)


def test_papel_desconhecido_ou_ausente_nao_pode_nada():
    for papel in (None, "", "gerente", "root"):
        assert not P.pode(papel, P.IMPORTAR_DADOS) and not P.pode(papel, P.GERENCIAR_USUARIOS)


def test_usuario_usa_a_mesma_regra():
    assert Usuario("a@b.org", "admin").pode(P.GERENCIAR_USUARIOS) and Usuario("a@b.org", "admin").e_admin
    assert not Usuario("a@b.org", "analista").pode(P.IMPORTAR_DADOS)
