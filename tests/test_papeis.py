"""Papeis e permissoes (sem banco)."""
from src.app.acesso import Usuario
from src.core import papeis as P

TODAS = (P.IMPORTAR_DADOS, P.GERENCIAR_USUARIOS, P.GERENCIAR_DADOS, P.VER_TECNICO)


def test_analista_so_consulta():
    assert not any(P.pode(P.ANALISTA, p) for p in TODAS)


def test_admin_gerente_so_importa():
    assert P.pode(P.ADMIN, P.IMPORTAR_DADOS)
    assert not any(P.pode(P.ADMIN, p) for p in TODAS if p != P.IMPORTAR_DADOS)      # sem tecnico, sem usuarios, sem gestao de dados


def test_super_admin_pode_tudo():
    assert all(P.pode(P.SUPER_ADMIN, p) for p in TODAS)


def test_papel_desconhecido_ou_ausente_nao_pode_nada():
    for papel in (None, "", "gerente", "root"):
        assert not any(P.pode(papel, p) for p in TODAS)


def test_usuario_usa_a_mesma_regra():
    assert Usuario("a@b.org", "super_admin").pode(P.VER_TECNICO) and Usuario("a@b.org", "super_admin").e_admin
    assert Usuario("a@b.org", "admin").e_admin and not Usuario("a@b.org", "admin").pode(P.GERENCIAR_USUARIOS)
    assert not Usuario("a@b.org", "analista").pode(P.IMPORTAR_DADOS)


def test_migracoes_nao_usam_percentual_que_o_executor_interpreta_como_parametro():
    """O migrar roda o SQL com exec_driver_sql (psycopg2): '%' vira marcador de parametro e quebra a migracao
    (falha real da 010 com %ROWTYPE e RAISE '...%'). Use || e variaveis escalares."""
    from pathlib import Path
    for f in (Path(__file__).resolve().parents[1] / "src" / "db" / "migracoes").glob("*.sql"):
        linhas = [l for l in f.read_text(encoding="utf-8").splitlines() if "%" in l and not l.lstrip().startswith("--")]
        assert not linhas, f"{f.name}: {linhas[:2]}"
