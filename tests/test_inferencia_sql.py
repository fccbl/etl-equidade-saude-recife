"""inferencia/sql/consultas_avancadas.sql e a copia legivel do SQL que o app roda: os dois nao podem divergir."""
from pathlib import Path

from src.app import consultas_avancadas as C

ARQUIVO = Path(__file__).resolve().parents[1] / "inferencia" / "sql" / "consultas_avancadas.sql"


def test_sql_da_pasta_inferencia_e_o_mesmo_do_app():
    texto = ARQUIVO.read_text(encoding="utf-8")
    for nome in ("SQL_ANTI_JOIN", "SQL_FULL_OUTER_JOIN", "SQL_SUBCONSULTA_MEDIA", "SQL_SUBCONSULTA_PROPORCAO"):
        assert getattr(C, nome).strip() in texto, f"{nome} mudou no app: regere inferencia/sql/consultas_avancadas.sql"
