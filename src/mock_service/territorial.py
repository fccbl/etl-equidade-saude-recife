"""Proporcao de raca/cor de cada Distrito Sanitario, a partir do Censo 2022 por bairro (tabela populacao_bairro)."""
import pandas as pd
from sqlalchemy import text

CATEGORIAS = {"branca": "Branca", "preta": "Preta", "amarela": "Amarela", "parda": "Parda", "indigena": "Indígena"}
ESQUEMAS_PERMITIDOS = {"api", "mock", "pec"}


def racas_por_distrito(con, esquema: str = "api") -> dict[str, dict[str, float]]:
    """{distrito: {raca: proporcao}} entre quem declarou cor ou raca (cada distrito soma 1)."""
    if esquema not in ESQUEMAS_PERMITIDOS:
        raise ValueError(esquema)
    df = pd.read_sql(text(
        f"SELECT distrito_sanitario_codigo AS distrito, sum(branca) AS branca, sum(preta) AS preta, sum(amarela) AS amarela, "
        f"sum(parda) AS parda, sum(indigena) AS indigena FROM {esquema}.populacao_bairro GROUP BY 1 ORDER BY 1"), con)
    if df.empty:
        raise RuntimeError("populacao_bairro vazia: rode python -m src.etl.atualizar_api --so ibge_censo_bairros")
    saida = {}
    for r in df.itertuples():
        contagens = {nome: float(getattr(r, col)) for col, nome in CATEGORIAS.items()}
        total = sum(contagens.values())
        saida[r.distrito] = {nome: v / total for nome, v in contagens.items()}
    return saida


def negra_por_distrito(racas: dict[str, dict[str, float]]) -> dict[str, float]:
    """Proporcao de pretos e pardos de cada distrito (entre quem declarou)."""
    return {d: p["Preta"] + p["Parda"] for d, p in racas.items()}
