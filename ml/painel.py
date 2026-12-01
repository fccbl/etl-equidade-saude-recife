"""Painel equipe x mes para o classificador de equipes com risco de baixo preenchimento.

Pergunta: dado o que se sabe ate o mes t, a equipe tera BAIXO preenchimento no mes t+1?
  * alvo  : indice composto do mes t+1 abaixo de LIMIAR_BAIXA (faixa "Baixa" de fn_classificar_completude);
  * indice: media das taxas de pergunta de raca/cor, deficiencia, orientacao e genero (os dois ultimos so 10+);
  * features: SO informacao ate o mes t (lags e medias historicas). O proprio mes t+1 nunca entra (sem vazamento).
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

LIMIAR_BAIXA = 0.50
CAMPOS = ["raca", "defi", "ori", "gen"]
HISTORICO_MINIMO = 2        # meses de historico para a equipe entrar no treino


@dataclass
class Painel:
    X: pd.DataFrame        # features (uma linha por equipe x mes t)
    y: pd.Series           # 1 = baixo preenchimento em t+1; NaN quando t+1 nao foi observado
    meta: pd.DataFrame     # equipe, mes (t), mes_alvo (t+1), distrito, comp_t


def de_gerador(a: pd.DataFrame) -> pd.DataFrame:
    """Saida de gerar().atendimentos -> formato comum."""
    return pd.DataFrame({
        "equipe": a["codigo_equipe"], "distrito": a["distrito_sanitario_codigo"],
        "mes": a["data_hora_atendimento"].dt.strftime("%Y-%m"), "prof": a["profissional_tipo"], "idade": a["idade"],
        "raca": a["raca_cor"].notna().astype(int), "defi": a["tem_deficiencia"].notna().astype(int),
        "ori": a["deseja_informar_orientacao_sexual"].notna().astype(int),
        "gen": a["deseja_informar_identidade_genero"].notna().astype(int)})


def de_view(v: pd.DataFrame) -> pd.DataFrame:
    """Colunas de v_atendimentos (codigo_equipe, distrito_sanitario_codigo, data_atendimento, ...) -> formato comum."""
    return pd.DataFrame({
        "equipe": v["codigo_equipe"], "distrito": v["distrito_sanitario_codigo"],
        "mes": pd.to_datetime(v["data_atendimento"]).dt.strftime("%Y-%m"), "prof": v["profissional_tipo"], "idade": v["idade"],
        "raca": v["raca_cor"].notna().astype(int), "defi": v["deficiencia_tipo"].notna().astype(int),
        "ori": v["deseja_informar_orientacao_sexual"].notna().astype(int),
        "gen": v["deseja_informar_identidade_genero"].notna().astype(int)})


def agregar_mensal(a: pd.DataFrame) -> pd.DataFrame:
    a = a.copy()
    adulto = a["idade"] >= 10
    a["ori"], a["gen"] = a["ori"].where(adulto), a["gen"].where(adulto)       # orientacao e genero so valem 10+
    a["acs"] = (a["prof"] == "ACS").astype(float)
    a["idoso"] = (a["idade"] >= 60).astype(float)
    m = a.groupby(["equipe", "mes"]).agg(n=("raca", "size"), raca=("raca", "mean"), defi=("defi", "mean"),
                                         ori=("ori", "mean"), gen=("gen", "mean"), acs=("acs", "mean"), idoso=("idoso", "mean"))
    m["comp"] = m[CAMPOS].mean(axis=1)
    return m


def construir_painel(a: pd.DataFrame) -> Painel:
    meses = sorted(a["mes"].unique())
    equipes = sorted(a["equipe"].unique())
    distrito = a.drop_duplicates("equipe").set_index("equipe")["distrito"]
    m = agregar_mensal(a).reindex(pd.MultiIndex.from_product([equipes, meses], names=["equipe", "mes"]))
    g = m.groupby(level="equipe")
    expand = lambda c: g[c].transform(lambda s: s.expanding().mean())

    f = pd.DataFrame(index=m.index)
    f["comp_t"] = m["comp"]
    f["comp_t1"] = g["comp"].shift(1)
    f["comp_hist"] = expand("comp")
    f["comp_ult3"] = g["comp"].transform(lambda s: s.rolling(3, min_periods=1).mean())
    for c in CAMPOS:
        f[f"{c}_hist"] = expand(c)
    f["n_t"] = m["n"]
    f["n_hist"] = expand("n")
    f["acs_hist"] = expand("acs")
    f["idoso_hist"] = expand("idoso")
    f["indice_mes"] = np.tile(np.arange(len(meses)), len(equipes))
    for d in sorted(distrito.unique()):
        f[f"dist_{d}"] = (distrito.reindex(f.index.get_level_values("equipe")).to_numpy() == d).astype(float)

    meses_alvo = pd.Series(meses[1:] + [None], index=meses)
    proximo = g["comp"].shift(-1)
    y = (proximo < LIMIAR_BAIXA).astype(float).where(proximo.notna())
    historico = g["comp"].transform(lambda s: s.notna().cumsum())
    meta = pd.DataFrame({"equipe": m.index.get_level_values("equipe"), "mes": m.index.get_level_values("mes"),
                         "distrito": distrito.reindex(m.index.get_level_values("equipe")).to_numpy(), "comp_t": m["comp"].to_numpy()},
                        index=m.index)
    meta["mes_alvo"] = meta["mes"].map(meses_alvo)
    meta["historico"] = historico.to_numpy()
    uso = m["comp"].notna().to_numpy() & (meta["historico"].to_numpy() >= HISTORICO_MINIMO)
    return Painel(f[uso].reset_index(drop=True), y[uso].reset_index(drop=True), meta[uso].reset_index(drop=True))
