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


def test_migracoes_nao_usam_percentual_que_o_executor_interpreta_como_parametro():
    """O migrar roda o SQL com exec_driver_sql (psycopg2): '%' vira marcador de parametro e quebra a migracao
    (falha real da 010 com %ROWTYPE e RAISE '...%'). Use || e variaveis escalares."""
    from pathlib import Path
    for f in (Path(__file__).resolve().parents[1] / "src" / "db" / "migracoes").glob("*.sql"):
        linhas = [l for l in f.read_text(encoding="utf-8").splitlines() if "%" in l and not l.lstrip().startswith("--")]
        assert not linhas, f"{f.name}: {linhas[:2]}"
