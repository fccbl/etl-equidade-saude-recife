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


# ---------------------------------------------------------------- apoio aos graficos das paginas Equidade e Estatistica
def proporcao_por_grupo(df: pd.DataFrame, grupo: str, categoria: str, valor: str, nome: str = "pct") -> pd.DataFrame:
    """Acrescenta `nome` = % de `valor` de cada `categoria` dentro do seu `grupo` (cada grupo soma 100).

    Calcule ANTES de filtrar categorias: filtrar depois mudaria o denominador e a barra restante viraria 100%.
    """
    total = df.groupby(grupo)[valor].transform("sum")
    return df.assign(**{nome: 100 * df[valor] / total.where(total > 0)})


def outliers_iqr(df: pd.DataFrame, grupo: str, coluna: str, fator: float = 1.5) -> pd.DataFrame:
    """Linhas fora de [Q1 - fator*IQR, Q3 + fator*IQR] dentro de cada grupo: os mesmos pontos que o boxplot desenha fora das hastes."""
    q1 = df.groupby(grupo)[coluna].transform(lambda s: s.quantile(0.25))
    q3 = df.groupby(grupo)[coluna].transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    return df[(df[coluna] < q1 - fator * iqr) | (df[coluna] > q3 + fator * iqr)]


def opcoes_sem(opcoes: list[str], escolhida: str | None) -> list[str]:
    """Opcoes de um seletor sem o valor ja escolhido no outro (dois eixos nao podem ter a mesma variavel)."""
    return [o for o in opcoes if o != escolhida]


def comparar_profissionais(evolucoes: dict[str, pd.DataFrame], k: str, n: str, inicio: str, fim: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compara um campo entre profissionais. `evolucoes`: profissional -> evolucao mensal (colunas `mes`, `k`, `n`).

    Devolve (serie mensal longa com taxa e IC, resumo do periodo por profissional com a taxa de todos os meses somados).
    """
    serie, resumo = [], []
    for prof, ev in evolucoes.items():
        e = ev[(ev["mes"] >= inicio) & (ev["mes"] <= fim)]
        if e.empty:
            continue
        serie.append(adicionar_taxa(e.assign(_k=e[k], _n=e[n]), "_k", "_n").assign(profissional=prof)[["mes", "profissional", "taxa_pct", "_n", "taxa_ok"]]
                     .rename(columns={"_n": "n"}))
        soma = pd.DataFrame({"_k": [int(e[k].sum())], "_n": [int(e[n].sum())]})
        resumo.append(adicionar_taxa(soma, "_k", "_n").assign(profissional=prof))
    if not serie:
        return pd.DataFrame(), pd.DataFrame()
    return pd.concat(serie, ignore_index=True), pd.concat(resumo, ignore_index=True).rename(columns={"_k": "k", "_n": "n"})
