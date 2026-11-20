"""Taxas com intervalo de confianca e regra de n minimo, usadas em todas as telas.

Regra do projeto (aulas 9 e 10): proporcao sem n suficiente nao e exibida como numero firme, e
taxa de categoria rara por equipe nao deve ser usada para ranquear.
"""
import math

import pandas as pd

N_MINIMO = 30        # abaixo disso a taxa e marcada como "n insuficiente"
Z95 = 1.959964


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """IC de Wilson para uma proporcao. (nan, nan) se n == 0."""
    if n <= 0:
        return math.nan, math.nan
    p = k / n
    d = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / d
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centro - meia), min(1.0, centro + meia)


def adicionar_taxa(df: pd.DataFrame, col_k: str, col_n: str, prefixo: str = "taxa") -> pd.DataFrame:
    """Acrescenta {prefixo}_pct, {prefixo}_ic_baixo, {prefixo}_ic_alto (em %) e {prefixo}_ok (n >= N_MINIMO)."""
    out = df.copy()
    ics = [wilson(int(k), int(n)) for k, n in zip(out[col_k], out[col_n])]
    n = out[col_n].astype(float)
    out[f"{prefixo}_pct"] = (100 * out[col_k] / n.where(n > 0)).astype(float)
    out[f"{prefixo}_ic_baixo"] = [100 * a for a, _ in ics]
    out[f"{prefixo}_ic_alto"] = [100 * b for _, b in ics]
    out[f"{prefixo}_ok"] = n >= N_MINIMO
    return out


def formatar_pct(valor: float | None, casas: int = 1) -> str:
    if valor is None or (isinstance(valor, float) and math.isnan(valor)):
        return "—"
    return f"{valor:.{casas}f}".replace(".", ",") + "%"


def formatar_dec(valor: float, casas: int = 1) -> str:
    """Numero com virgula decimal (pt-BR). Use no numero, nunca na frase: trocar ponto por virgula numa frase quebra a pontuacao."""
    return f"{valor:.{casas}f}".replace(".", ",")


def formatar_numero(valor: float | None, casas: int = 2) -> str:
    """Inteiro com ponto de milhar; fracionario com virgula decimal e milhar com ponto."""
    if valor is None or (isinstance(valor, float) and math.isnan(valor)):
        return "—"
    if float(valor).is_integer():
        return f"{int(valor):,}".replace(",", ".")
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_int(valor: int | float) -> str:
    return f"{int(valor):,}".replace(",", ".")
