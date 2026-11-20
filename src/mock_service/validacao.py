"""Validacao estatistica do mock contra as referencias de params/ (script 03 + aulas 9 e 10).

Por categoria: estimativa, IC de Wilson, teste z bilateral e tolerancia
  (referencia >= 5%  -> diferenca de ate 1 p.p.;
   referencia <  5%  -> p0 dentro do IC).
Por variavel: qui-quadrado de aderencia (so com esperado >= 5; senao agrupar).
Mostra SEMPRE a diferenca em p.p. junto do p-valor: com n grande, significativo != importante.
"""
import math

import numpy as np
import pandas as pd
from scipy import stats

from params import modelo_aula09 as P

ALFA = 0.05
RARAS_ORIENTACAO = ["Assexual", "Pansexual", "Outro"]


def _teste(variavel: str, categoria: str, k: int, n: int, p0: float, confianca: float) -> dict:
    p_hat = k / n
    z = (p_hat - p0) / math.sqrt(p0 * (1 - p0) / n)
    ic = stats.binomtest(k, n, p0).proportion_ci(confidence_level=confianca, method="wilson")
    dif = p_hat - p0
    dentro = abs(dif) <= 0.01 if p0 >= 0.05 else (ic.low <= p0 <= ic.high)
    return {"variavel": variavel, "categoria": categoria, "referencia": p0, "estimativa": p_hat, "n": n,
            "ic_baixo": ic.low, "ic_alto": ic.high, "z": z, "p_valor": 2 * stats.norm.sf(abs(z)),
            "dif_pp": 100 * dif, "dentro_tolerancia": bool(dentro)}


def _qui(variavel: str, obs: list[int], ref: list[float]) -> dict:
    obs_a, p = np.array(obs, float), np.array(ref, float)
    esp = p / p.sum() * obs_a.sum()
    r = stats.chisquare(obs_a, esp)
    return {"variavel": variavel, "n": int(obs_a.sum()), "gl": len(obs) - 1, "qui2": float(r.statistic),
            "p_valor": float(r.pvalue), "menor_esperado": float(esp.min()),
            "aproximacao_valida": bool(esp.min() >= 5)}


def validar(atend: pd.DataFrame, confianca: float = 0.95) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna (testes por categoria, testes globais)."""
    linhas, globais = [], []

    # "deseja informar?" -> Nao (referencia H1)
    for campo, rotulo in (("deseja_informar_identidade_genero", "Informa gênero"),
                          ("deseja_informar_orientacao_sexual", "Informa orientação")):
        d = atend[campo].dropna()
        linhas.append(_teste(rotulo, "Não", int((~d.astype(bool)).sum()), len(d), P.P_NAO, confianca))

    # identidade de genero (entre quem informou)
    g = atend["identidade_genero"].dropna()
    for c in P.CATEGORIAS_GENERO:
        linhas.append(_teste("Identidade de gênero", c, int((g == c).sum()), len(g), P.PROBS_GENERO[c], confianca))
    globais.append(_qui("Identidade de gênero", [int((g == c).sum()) for c in P.CATEGORIAS_GENERO],
                        list(P.PROBS_GENERO.values())))

    # orientacao (raras agrupadas)
    o = atend["orientacao_sexual"].dropna()
    ref_o = P.referencias_orientacao()
    for c in ["Heterossexual", "Gay", "Lésbica", "Bissexual"]:
        linhas.append(_teste("Orientação sexual", c, int((o == c).sum()), len(o), ref_o[c], confianca))
    linhas.append(_teste("Orientação sexual", "Assexual, pansexual ou outro", int(o.isin(RARAS_ORIENTACAO).sum()),
                         len(o), sum(ref_o[c] for c in RARAS_ORIENTACAO), confianca))
    perguntados = atend["deseja_informar_orientacao_sexual"].notna().sum()
    lgb = int(o.isin(["Gay", "Lésbica", "Bissexual"]).sum())
    linhas.append(_teste("Orientação sexual", "LGB (entre todos os perguntados)", lgb, int(perguntados),
                         P.P_LGB_RECIFE, confianca))
    grupos = ["Heterossexual", "Gay", "Lésbica", "Bissexual"]
    globais.append(_qui("Orientação sexual (5 grupos)",
                        [int((o == c).sum()) for c in grupos] + [int(o.isin(RARAS_ORIENTACAO).sum())],
                        [ref_o[c] for c in grupos] + [sum(ref_o[c] for c in RARAS_ORIENTACAO)]))

    # raca/cor
    r = atend["raca_cor"].dropna()
    for c, p0 in P.PROBS_RACA.items():
        linhas.append(_teste("Raça/cor", c, int((r == c).sum()), len(r), p0, confianca))
    linhas.append(_teste("Raça/cor", "Negra (preta + parda)", int(r.isin(["Preta", "Parda"]).sum()), len(r),
                         P.PROBS_RACA["Preta"] + P.PROBS_RACA["Parda"], confianca))
    globais.append(_qui("Raça/cor", [int((r == c).sum()) for c in P.PROBS_RACA], list(P.PROBS_RACA.values())))

    # deficiencia (base do Censo: 2 anos ou mais, entre quem teve o campo perguntado)
    d = atend[atend["tem_deficiencia"].notna() & (atend["idade"] >= P.IDADE_MINIMA_CENSO_DEFICIENCIA)]
    n_d = len(d)
    linhas.append(_teste("Deficiência", "Alguma deficiência", int(d["tem_deficiencia"].astype(bool).sum()), n_d,
                         P.P_DEFICIENCIA, confianca))
    ref_d = P.referencias_deficiencia()
    for c, p0 in ref_d.items():
        linhas.append(_teste("Deficiência", c, int((d["deficiencia_censo"] == c).sum()), n_d, p0, confianca))
    obs_d = [int((d["deficiencia_censo"] == c).sum()) for c in ref_d]
    globais.append(_qui("Deficiência (6 categorias)", obs_d + [n_d - sum(obs_d)],
                        list(ref_d.values()) + [1 - P.P_DEFICIENCIA]))

    return pd.DataFrame(linhas), pd.DataFrame(globais)
