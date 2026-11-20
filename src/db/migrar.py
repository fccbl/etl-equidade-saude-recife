"""Aplica as migracoes SQL da v2 de forma idempotente.

Arquivos em src/db/migracoes/:
  NNN_nome.sql             -> aplicado uma vez, no banco inteiro
  NNN_nome.por_fonte.sql   -> aplicado uma vez em CADA schema de fonte (api, mock, pec),
                              com search_path apontando para o schema

Uso (na raiz do projeto):  python -m src.db.migrar
"""
from pathlib import Path

from sqlalchemy import create_engine, text

from src.core.config import FONTES, database_url

PASTA = Path(__file__).parent / "migracoes"
RODAPE_GRANTS = (
    "GRANT USAGE ON SCHEMA {s} TO v2_leitura, v2_importador; "
    "GRANT SELECT ON ALL TABLES IN SCHEMA {s} TO v2_leitura, v2_importador; "
    "DO $$ BEGIN IF to_regclass('{s}.log_auditoria') IS NOT NULL THEN "
    "REVOKE ALL ON {s}.log_auditoria FROM v2_leitura, v2_importador; END IF; END $$;"
)


def _versao(arquivo: Path) -> str:
    return arquivo.name.split(".")[0]


def migrar() -> None:
    engine = create_engine(database_url())
    with engine.begin() as con:
        con.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS app")
        con.exec_driver_sql(
            "CREATE TABLE IF NOT EXISTS app.schema_migracoes ("
            " versao text NOT NULL, escopo text NOT NULL,"
            " aplicada_em timestamptz NOT NULL DEFAULT now(),"
            " PRIMARY KEY (versao, escopo))"
        )
    for arquivo in sorted(PASTA.glob("*.sql")):
        por_fonte = arquivo.name.endswith(".por_fonte.sql")
        escopos = list(FONTES) if por_fonte else ["global"]
        sql = arquivo.read_text(encoding="utf-8")
        for escopo in escopos:
            with engine.begin() as con:
                ja = con.execute(
                    text("SELECT 1 FROM app.schema_migracoes WHERE versao=:v AND escopo=:e"),
                    {"v": _versao(arquivo), "e": escopo},
                ).scalar()
                if ja:
                    continue
                if por_fonte:
                    con.exec_driver_sql(f"CREATE SCHEMA IF NOT EXISTS {escopo}")
                    con.exec_driver_sql(f"SET LOCAL search_path TO {escopo}, app")
                con.exec_driver_sql(sql)
                if por_fonte:
                    con.exec_driver_sql(RODAPE_GRANTS.format(s=escopo))
                con.execute(
                    text("INSERT INTO app.schema_migracoes (versao, escopo) VALUES (:v, :e)"),
                    {"v": _versao(arquivo), "e": escopo},
                )
                print(f"aplicada {arquivo.name} [{escopo}]")
    print("migracoes em dia")


if __name__ == "__main__":
    migrar()
