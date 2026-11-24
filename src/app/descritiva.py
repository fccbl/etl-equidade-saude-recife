"""Estatistica descritiva das equipes (pagina Estatistica): medidas de posicao e dispersao, frequencias e correlacoes.

Unidade de analise: a EQUIPE no periodo escolhido (soma dos meses). Por equipe e mes o n e pequeno; somando o periodo,
cada equipe tem n suficiente para a taxa ser estavel. Funcoes puras (sem Streamlit nem banco), para serem testadas.
"""
import math

import numpy as np
import pandas as pd
from scipy import stats

# indicador -> (rotulo, numerador, denominador)
INDICADORES = {
    "raca": ("Raça/cor", "perguntou_raca", "atendimentos"),
    "deficiencia": ("Deficiência", "perguntou_deficiencia", "atendimentos"),
    "orientacao": ("Orientação sexual (10+)", "perguntou_orientacao", "atendimentos_10_mais"),
    "genero": ("Identidade de gênero (10+)", "perguntou_genero", "atendimentos_10_mais"),
}
# variaveis numericas por equipe (coluna -> rotulo), usadas na correlacao
VARIAVEIS = {**{f"{k}_pct": v[0] for k, v in INDICADORES.items()},
             "atendimentos": "Atendimentos", "acs_pct": "% atend. de ACS", "idosos_pct": "% atend. de idosos (60+)"}
CONTAGENS = ["atendimentos", "atendimentos_10_mais", "perguntou_raca", "perguntou_deficiencia", "perguntou_orientacao",
             "perguntou_genero", "atend_acs", "atend_idosos"]
LARGURA_CLASSE = 5          # pontos percentuais por classe do histograma (e da classe modal)


def _pct(k: pd.Series, n: pd.Series) -> pd.Series:
    return (100 * k / n.where(n > 0)).astype(float)


def por_equipe(equipe_mes: pd.DataFrame, inicio: str | None = None, fim: str | None = None) -> pd.DataFrame:
    """Soma os meses [inicio, fim] por equipe e calcula as taxas (%). Meses no formato AAAA-MM."""
    m = equipe_mes
    if inicio:
        m = m[m["mes"] >= inicio]
    if fim:
        m = m[m["mes"] <= fim]
    if m.empty:
        return pd.DataFrame(columns=["codigo_equipe", "nome_equipe", "distrito", *CONTAGENS, *VARIAVEIS])
    eq = m.groupby(["codigo_equipe", "nome_equipe", "distrito"], as_index=False)[CONTAGENS].sum()
    for chave, (_, k, n) in INDICADORES.items():
        eq[f"{chave}_pct"] = _pct(eq[k], eq[n])
    eq["acs_pct"] = _pct(eq["atend_acs"], eq["atendimentos"])
    eq["idosos_pct"] = _pct(eq["atend_idosos"], eq["atendimentos"])
    return eq


def classe_modal(valores: pd.Series, largura: float = LARGURA_CLASSE) -> tuple[float, float] | None:
    """Classe [a, b) mais frequente. Para variavel continua (taxa) a moda e a da classe, nao a de um valor exato."""
    v = valores.dropna()
    if v.empty:
        return None
    inicio = np.floor(v / largura) * largura
    a = float(inicio.value_counts().sort_index().idxmax())            # empate: a menor classe
    return a, a + largura


def moda_discreta(valores: pd.Series) -> list:
    """Valores mais frequentes de uma variavel discreta (pode haver mais de um)."""
    v = valores.dropna()
    return [] if v.empty else sorted(v.mode().tolist())


def medidas(valores: pd.Series) -> dict:
    """Medidas de posicao e dispersao (variancia e desvio AMOSTRAIS, ddof=1)."""
    v = valores.dropna().astype(float)
    n = len(v)
    if n == 0:
        return {"n": 0}
    media, dp = float(v.mean()), float(v.std(ddof=1)) if n > 1 else math.nan
    q1, mediana, q3 = (float(x) for x in v.quantile([0.25, 0.5, 0.75]))
    return {"n": n, "media": media, "mediana": mediana, "classe_modal": classe_modal(v),
            "variancia": float(v.var(ddof=1)) if n > 1 else math.nan, "desvio_padrao": dp,
            "cv_pct": 100 * dp / media if media else math.nan, "minimo": float(v.min()), "q1": q1, "q3": q3,
            "maximo": float(v.max()), "iqr": q3 - q1, "assimetria": float(stats.skew(v, bias=False)) if n > 2 and dp > 0 else math.nan}   # constante: nao ha assimetria


def tabela_medidas(eq: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por indicador com todas as medidas (para a tabela e o Excel)."""
    linhas = []
    for chave, (rotulo, _, _) in INDICADORES.items():
        m = medidas(eq[f"{chave}_pct"]) if len(eq) else {"n": 0}
        cm = m.get("classe_modal")
        linhas.append({"Indicador": rotulo, "Equipes": m["n"], "Média": m.get("media"), "Mediana": m.get("mediana"),
                       "Classe modal": f"{cm[0]:.0f}–{cm[1]:.0f}%" if cm else "—", "Variância": m.get("variancia"),
                       "Desvio padrão": m.get("desvio_padrao"), "CV (%)": m.get("cv_pct"), "Mínimo": m.get("minimo"),
                       "Q1": m.get("q1"), "Q3": m.get("q3"), "Máximo": m.get("maximo"), "Assimetria": m.get("assimetria")})
    return pd.DataFrame(linhas)


def correlacao(eq: pd.DataFrame, x: str, y: str) -> dict:
    """Pearson (linear) e Spearman (ordem) entre duas colunas, com p-valor e a reta de minimos quadrados."""
    d = eq[[x, y]].dropna()
    if len(d) < 3 or d[x].nunique() < 2 or d[y].nunique() < 2:
        return {"n": len(d)}
    p = stats.pearsonr(d[x], d[y])
    s = stats.spearmanr(d[x], d[y])
    reta = stats.linregress(d[x], d[y])
    return {"n": len(d), "pearson": float(p.statistic), "p_pearson": float(p.pvalue), "spearman": float(s.statistic),
            "p_spearman": float(s.pvalue), "inclinacao": float(reta.slope), "intercepto": float(reta.intercept)}


def matriz_correlacao(eq: pd.DataFrame, metodo: str = "pearson") -> pd.DataFrame:
    """Formato longo (var_x, var_y, r) para o mapa de calor."""
    cols = [c for c in VARIAVEIS if c in eq and eq[c].notna().sum() >= 3 and eq[c].nunique() > 1]
    r = eq[cols].corr(method=metodo)
    r.index = r.columns = [VARIAVEIS[c] for c in cols]
    return r.rename_axis("var_x").reset_index().melt(id_vars="var_x", var_name="var_y", value_name="r")


def forca(r: float) -> str:
    """Leitura usual do |r| (convencao didatica, nao regra)."""
    a = abs(r)
    return "desprezível" if a < 0.1 else "fraca" if a < 0.3 else "moderada" if a < 0.5 else "forte" if a < 0.7 else "muito forte"


def serie_mensal(equipe_mes: pd.DataFrame, chave: str, inicio: str | None = None, fim: str | None = None,
                 n_minimo: int = 1) -> pd.DataFrame:
    """Por mes: media, mediana e desvio padrao da taxa ENTRE equipes (equipes com ao menos n_minimo no mes)."""
    _, k, n = INDICADORES[chave]
    m = equipe_mes
    if inicio:
        m = m[m["mes"] >= inicio]
    if fim:
        m = m[m["mes"] <= fim]
    m = m[m[n] >= n_minimo].assign(taxa=lambda d: _pct(d[k], d[n]))
    if m.empty:
        return pd.DataFrame(columns=["mes", "equipes", "media", "mediana", "dp", "inferior", "superior"])
    s = m.groupby("mes")["taxa"].agg(equipes="count", media="mean", mediana="median", dp="std").reset_index()
    s["dp"] = s["dp"].fillna(0.0)
    s["inferior"], s["superior"] = (s["media"] - s["dp"]).clip(lower=0), (s["media"] + s["dp"]).clip(upper=100)
    return s


def tendencia(serie: pd.DataFrame) -> dict | None:
    """Reta da media mensal no tempo: inclinacao em pontos percentuais por mes e p-valor (teste de inclinacao zero)."""
    if len(serie) < 3:
        return None
    r = stats.linregress(np.arange(len(serie)), serie["media"].astype(float))
    return {"inclinacao": float(r.slope), "p": float(r.pvalue), "r2": float(r.rvalue ** 2)}
