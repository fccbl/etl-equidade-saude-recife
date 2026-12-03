"""KPI justo de preenchimento por equipe: o indice observado, ajustado pelo CONTEXTO e com a incerteza do volume.

Por que nao ranquear pelo percentual bruto: uma equipe com mais ACS (que perguntam menos em todos os campos, ver o EDA), com mais
criancas (orientacao e genero so valem para 10+) ou com poucos atendimentos no mes tem um indice mais baixo ou mais ruidoso por
CONTEXTO, nao por desempenho. O KPI compara cada equipe com o que seria ESPERADO para o seu contexto:

  1. Modelo de contexto (regressao linear, equipe-mes): indice ~ % ACS + % idosos + % criancas + log(volume) + tendencia do mes.
     A equipe nao entra no modelo: o que sobra (o residuo) e o efeito da equipe.
  2. Residuo da equipe = media dos residuos mensais ponderada pelo volume.
  3. Encolhimento (empirical Bayes): equipes com poucos atendimentos tem o residuo puxado para 0, na medida da incerteza
     (var_entre_equipes / (var_entre_equipes + var_ruido / atendimentos)).
  4. Faixa pelo intervalo de 95%: "abaixo do esperado" so se o IC inteiro fica abaixo de 0; "acima" so se fica acima; senao "dentro".

Sem banco: usa ml/data/atendimentos_mock.csv.gz. Em dado sintetico e demonstracao da tecnica.
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression
from sklearn.metrics import roc_auc_score

from ml.painel import agregar_mensal

ATENDIMENTOS_CSV = Path(__file__).resolve().parents[1] / "ml" / "data" / "atendimentos_mock.csv.gz"
CONTEXTO = ["acs", "idoso", "crianca", "ln_n", "indice_mes"]
LIMIAR = 0.50
EXP_KPI = "equidados-ml-4-kpi-justo"


def contexto_de_atendimentos(comum: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por equipe x mes a partir do formato comum de ml.painel (equipe, distrito, mes, prof, idade, raca, defi, ori, gen)."""
    m = agregar_mensal(comum)
    m["crianca"] = comum.assign(c=(comum["idade"] < 10).astype(float)).groupby(["equipe", "mes"])["c"].mean()
    m["ln_n"] = np.log(m["n"])
    meses = sorted(comum["mes"].unique())
    m = m.reset_index()
    m["indice_mes"] = m["mes"].map({x: i for i, x in enumerate(meses)})
    m["distrito"] = m["equipe"].map(comum.drop_duplicates("equipe").set_index("equipe")["distrito"])
    return m


def contexto_mensal(caminho: Path | str = ATENDIMENTOS_CSV) -> pd.DataFrame:
    """Uma linha por equipe x mes: indice composto (comp), volume (n) e as variaveis de contexto (le o CSV do mock, sem banco)."""
    a = pd.read_csv(caminho, parse_dates=["data_hora_atendimento"], dtype={"codigo_equipe": str, "distrito_sanitario_codigo": str})
    comum = pd.DataFrame({
        "equipe": a["codigo_equipe"], "distrito": a["distrito_sanitario_codigo"], "mes": a["data_hora_atendimento"].dt.strftime("%Y-%m"),
        "prof": a["profissional_tipo"], "idade": a["idade"], "raca": a["raca_cor"].notna().astype(int),
        "defi": a["tem_deficiencia"].notna().astype(int), "ori": a["deseja_informar_orientacao_sexual"].notna().astype(int),
        "gen": a["deseja_informar_identidade_genero"].notna().astype(int)})
    return contexto_de_atendimentos(comum)


@dataclass
class KPI:
    equipes: pd.DataFrame        # uma linha por equipe
    coeficientes: pd.Series      # modelo de contexto (efeito de cada variavel no indice)
    var_entre: float             # variancia verdadeira entre equipes (apos tirar o ruido)
    ruido: float                 # variancia por atendimento (tau^2)


def calcular(ctx: pd.DataFrame, ate_mes: str | None = None) -> KPI:
    """KPI de cada equipe usando so os meses ate `ate_mes` (inclusive). Sem `ate_mes`, usa todos."""
    d = ctx if ate_mes is None else ctx[ctx["mes"] <= ate_mes]
    d = d.dropna(subset=["comp"] + CONTEXTO).copy()
    lm = LinearRegression().fit(d[CONTEXTO], d["comp"])
    d["esperado"] = lm.predict(d[CONTEXTO])
    d["residuo"] = d["comp"] - d["esperado"]

    def pond(x: pd.Series) -> float:
        return float(np.average(x, weights=d.loc[x.index, "n"]))

    g = d.groupby("equipe")
    eq = pd.DataFrame({"distrito": g["distrito"].first(), "atendimentos": g["n"].sum(), "meses": g["mes"].nunique(),
                       "observado": g["comp"].apply(pond), "esperado": g["esperado"].apply(pond), "residuo_bruto": g["residuo"].apply(pond)})
    d = d.join(eq["residuo_bruto"].rename("rb"), on="equipe")
    tau2 = float((d["n"] * (d["residuo"] - d["rb"]) ** 2).sum() / max(len(d) - len(eq), 1))     # variancia por atendimento
    ruido_eq = tau2 / eq["atendimentos"]
    var_entre = float(max(eq["residuo_bruto"].var() - ruido_eq.mean(), 1e-6))
    B = var_entre / (var_entre + ruido_eq)                                                       # peso do dado da equipe (0 a 1)
    eq["fator_confianca"] = B
    eq["kpi_ajustado"] = B * eq["residuo_bruto"]
    eq["erro_padrao"] = np.sqrt(B * ruido_eq)
    eq["ic_baixo"], eq["ic_alto"] = eq["kpi_ajustado"] - 1.96 * eq["erro_padrao"], eq["kpi_ajustado"] + 1.96 * eq["erro_padrao"]
    eq["situacao"] = np.where(eq["ic_alto"] < 0, "abaixo do esperado", np.where(eq["ic_baixo"] > 0, "acima do esperado", "dentro do esperado"))
    eq["posicao_bruta"] = eq["observado"].rank(method="first").astype(int)           # 1 = menor indice bruto
    eq["posicao_ajustada"] = eq["kpi_ajustado"].rank(method="first").astype(int)     # 1 = mais abaixo do esperado
    eq = eq.reset_index().sort_values("posicao_ajustada").reset_index(drop=True)
    return KPI(eq, pd.Series(lm.coef_, index=CONTEXTO), var_entre, tau2)


def comparar_rankings(k: KPI, fracao: float = 0.20) -> dict:
    """Quanto o ajuste muda a priorizacao: correlacao de postos e quantas equipes do 'top' (menores) mudam."""
    eq = k.equipes
    n_top = max(1, int(np.ceil(fracao * len(eq))))
    bruto = set(eq.nsmallest(n_top, "posicao_bruta")["equipe"])
    ajustado = set(eq.nsmallest(n_top, "posicao_ajustada")["equipe"])
    return {"spearman_postos": float(spearmanr(eq["posicao_bruta"], eq["posicao_ajustada"])[0]), "n_top": n_top,
            "equipes_que_saem_do_top": len(bruto - ajustado), "equipes_que_entram_no_top": len(ajustado - bruto),
            "equipes_abaixo_do_esperado": int((eq["situacao"] == "abaixo do esperado").sum()),
            "equipes_acima_do_esperado": int((eq["situacao"] == "acima do esperado").sum())}


def validade_preditiva(ctx: pd.DataFrame, meses_alvo: list[str]) -> pd.DataFrame:
    """O KPI ajustado preve melhor o baixo preenchimento do mes seguinte que o indice bruto? (usa so meses ate t para prever t+1)"""
    meses = sorted(ctx["mes"].unique())
    y_all, s_ajust, s_hist, s_ult = [], [], [], []
    for alvo in meses_alvo:
        t = meses[meses.index(alvo) - 1]
        k = calcular(ctx, ate_mes=t).equipes.set_index("equipe")
        real = ctx[ctx["mes"] == alvo].set_index("equipe")["comp"].reindex(k.index)
        ult = ctx[ctx["mes"] == t].set_index("equipe")["comp"].reindex(k.index)
        y_all.append((real < LIMIAR).astype(int).to_numpy())
        s_ajust.append(-k["kpi_ajustado"].to_numpy())             # quanto menor o KPI, maior o risco
        s_hist.append(1 - k["observado"].to_numpy())
        s_ult.append(1 - ult.fillna(ult.median()).to_numpy())
    y = np.concatenate(y_all)
    linhas = [("KPI ajustado (contexto + encolhimento)", np.concatenate(s_ajust)), ("Índice bruto: média até o mês", np.concatenate(s_hist)),
              ("Índice bruto: último mês", np.concatenate(s_ult))]
    return pd.DataFrame([{"medida": nome, "auc": float(roc_auc_score(y, s))} for nome, s in linhas])


def simular_contexto_variado(seed: int = 3, n_equipes: int = 60, meses: int = 6) -> pd.DataFrame:
    """Simulacao CONTROLADA para mostrar o ajuste agindo: o indice cai com o % de ACS (contexto), cada equipe tem um efeito proprio
    pequeno e o mix de ACS e o volume variam MUITO entre equipes (no mock real o mix e parecido: ~60% em toda parte)."""
    rng = np.random.default_rng(seed)
    efeito = rng.normal(0, 0.04, n_equipes)
    acs_equipe = rng.uniform(0.2, 0.9, n_equipes)
    volume = rng.integers(8, 60, n_equipes)
    linhas = []
    for e in range(n_equipes):
        for m in range(meses):
            acs = float(np.clip(acs_equipe[e] + rng.normal(0, 0.03), 0, 1))
            n = int(max(5, volume[e] + rng.integers(-3, 4)))
            comp = 0.75 - 0.35 * acs + efeito[e] + rng.normal(0, 0.15 / np.sqrt(n))
            linhas.append({"equipe": f"E{e:03d}", "distrito": "01", "mes": f"2026-{m + 1:02d}", "n": n, "comp": comp, "acs": acs,
                           "idoso": 0.2, "crianca": 0.1, "ln_n": np.log(n), "indice_mes": m})
    return pd.DataFrame(linhas)


def registrar_mlflow(ctx: pd.DataFrame, meses_alvo: list[str]) -> str:
    import tempfile
    from ml import rastreio
    k = calcular(ctx)
    cmp_ = comparar_rankings(k)
    val = validade_preditiva(ctx, meses_alvo)
    mlflow = rastreio.configurar(EXP_KPI)
    with mlflow.start_run(run_name="KPI justo · contexto + encolhimento") as run:
        mlflow.set_tags({"etapa": "kpi-justo", "sintetico": "True"})
        mlflow.log_params({"contexto": ",".join(CONTEXTO), "modelo_contexto": "regressão linear (equipe-mês)", "encolhimento": "empirical Bayes ponderado por volume",
                           "ic": "95%", "meses_alvo_validade": ",".join(meses_alvo)})
        mlflow.log_metrics({**{f"coef_{c}": float(v) for c, v in k.coeficientes.items()}, "var_entre_equipes": k.var_entre, "ruido_por_atendimento": k.ruido,
                            **{k2: float(v) for k2, v in cmp_.items()},
                            **{f"auc_{i}": float(v) for i, v in zip(["kpi_ajustado", "bruto_hist", "bruto_ultimo"], val["auc"])}})
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "kpi_por_equipe.csv"
            k.equipes.to_csv(caminho, index=False)
            mlflow.log_artifact(str(caminho), "tabelas")
        return run.info.run_id


if __name__ == "__main__":
    contexto = contexto_mensal()
    k = calcular(contexto)
    print("Coeficientes do modelo de contexto (efeito no índice composto):"); print(k.coeficientes.round(4).to_string())
    print("\nComparação dos rankings:", {a: round(b, 3) if isinstance(b, float) else b for a, b in comparar_rankings(k).items()})
    print("\nSituação das equipes:"); print(k.equipes["situacao"].value_counts().to_string())
    print("\nValidade preditiva (AUC, meses-alvo 2026-07 e 2026-08):"); print(validade_preditiva(contexto, ["2026-07", "2026-08"]).round(3).to_string(index=False))
