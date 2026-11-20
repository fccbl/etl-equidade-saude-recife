"""Camada de acesso: devolve um engine ja apontado para o schema da fonte escolhida.

O dashboard e o agente consultam apenas views (v_atendimentos, v_equipes, ...),
que existem com o mesmo nome em cada schema (api, mock, pec). Assim nao
precisam saber de qual fonte vem o dado.

Papeis: com login dedicado configurado (NEON_DATABASE_URL_LEITURA / _IMPORTADOR) o engine conecta DIRETO como
esse papel. Sem ele (so em desenvolvimento), usa a conta dona e assume o papel por SET ROLE.
"""
from functools import lru_cache

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine

from src.core.config import FONTES, database_url, usa_login_dedicado

PAPEIS_PERMITIDOS = {"v2_leitura", "v2_importador"}


@lru_cache(maxsize=None)
def obter_engine(fonte: str, papel: str | None = None) -> Engine:
    if fonte not in FONTES:  # tambem impede injecao no search_path
        raise ValueError(f"Fonte desconhecida: {fonte!r}. Use uma de {list(FONTES)}")
    if papel is not None and papel not in PAPEIS_PERMITIDOS:
        raise ValueError(f"Papel desconhecido: {papel!r}")
    assumir_papel = papel is not None and not usa_login_dedicado(papel)       # dev: SET ROLE; com login dedicado: nao precisa
    engine = create_engine(database_url(papel), pool_pre_ping=True)

    @event.listens_for(engine, "connect")
    def _definir_search_path(dbapi_conn, _):
        with dbapi_conn.cursor() as cur:
            cur.execute(f"SET search_path TO {fonte}, app")
            if assumir_papel:
                cur.execute(f"SET ROLE {papel}")
        dbapi_conn.commit()

    return engine


def metadados(fonte: str) -> dict:
    """Rotulo, indicador de sintetico e data de referencia da fonte (selo na interface)."""
    with obter_engine(fonte, "v2_leitura").connect() as con:
        linha = con.execute(
            text("SELECT * FROM app.fonte_metadados WHERE fonte = :f"), {"f": fonte}
        ).mappings().one()
    return dict(linha)
