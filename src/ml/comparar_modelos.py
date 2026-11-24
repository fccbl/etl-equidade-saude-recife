"""Comparacao de modelos do EquiDados: validacao cruzada TEMPORAL, busca de hiperparametros e holdout temporal.

Pergunta: a equipe tera baixo preenchimento (indice composto < 50%) no mes seguinte? (ver notebooks/01_eda.ipynb)

Estrategia de validacao (e por que):
  * HOLDOUT temporal: os 2 ultimos meses-alvo ficam so para o teste final; nada disso e visto na escolha de modelo.
  * VALIDACAO CRUZADA temporal (janela expansivel) so no treino: treina nos meses ate m e valida em m+1. Um KFold comum embaralharia
    meses e deixaria o modelo "ver o futuro" (o indice sobe ao longo do tempo e a equipe tem nivel persistente: r ~ 0,87).
  * LEAVE-ONE-OUT: nao se aplica. Sao ~1.700 linhas de treino com dependencia temporal e por equipe; deixar uma linha de fora deixaria as
    outras linhas da MESMA equipe no treino (vazamento) e custaria uma ficha de treino por linha sem ganho de informacao.
  * BUSCA: GridSearchCV nos espacos pequenos (KNN, arvore, logistica), RandomizedSearchCV nos grandes (Random Forest, AdaBoost,
    gradient boosting), sempre sobre os mesmos folds temporais. Metrica de escolha: AUC (a classe positiva e ~24%, entao nao se usa acuracia).
  * ESCOLHA do melhor modelo: maior AUC MEDIO na validacao cruzada, decidido ANTES de olhar o holdout.
  * INCERTEZA: IC 95% do AUC no holdout por bootstrap POR EQUIPE (as linhas da mesma equipe nao sao independentes).
Baselines que todo modelo precisa vencer: prevalencia, persistencia e media historica.

Uso:  python -m src.ml.comparar_modelos            (so imprime)   |   python -m src.ml.comparar_modelos --mlflow
"""
import argparse
import math
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import AdaBoostClassifier, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, cross_validate
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.ml.modelo import CAPACIDADE, MESES_TESTE, SEMENTE, _linha

PAINEL_CSV = Path(__file__).resolve().parents[2] / "data" / "ml" / "painel_equipe_mes.csv"
ALVO = "baixo_preenchimento_mes_seguinte"
NAO_FEATURES = ["equipe", "mes", "distrito", "mes_alvo", ALVO]
SCORING = {"auc": "roc_auc", "pr_auc": "average_precision"}
# experimentos do MLflow (um por etapa da comparacao)
EXP_CV = "equidados-ml-1-validacao-cruzada"
EXP_BUSCA = "equidados-ml-2-busca-hiperparametros"
EXP_HOLDOUT = "equidados-ml-3-avaliacao-holdout"
MODELO_MELHOR = "equidados-risco-melhor"


@dataclass
class Candidato:
    nome: str
    familia: str            # "lista" = KNN, arvore, Random Forest, AdaBoost (pedidos no enunciado); "extra" = modelo adicional
    estimador: Pipeline
    espaco: dict
    busca: str              # "grid" ou "random"
    n_iter: int = 0


@dataclass
class Dados:
    X: pd.DataFrame
    y: np.ndarray
    meta: pd.DataFrame
    treino: np.ndarray      # posicoes (em X) do treino
    teste: np.ndarray
    folds: list             # [(idx_treino, idx_validacao)] temporais, so dentro do treino
    meses_treino: list
    meses_teste: list


@dataclass
class Resultado:
    cv_padrao: pd.DataFrame          # uma linha por modelo com hiperparametros padrao: AUC e PR-AUC por fold
    busca: pd.DataFrame              # todos os candidatos testados (modelo, params, auc medio/desvio)
    melhores: pd.DataFrame           # melhor combinacao por modelo (pela CV)
    holdout: pd.DataFrame            # metricas no holdout, com IC95% do AUC; baselines incluidos
    estimadores: dict = field(default_factory=dict)   # modelo -> pipeline reajustado no treino com os melhores params
    escolhido: str = ""              # maior AUC medio na CV
    dados: Dados | None = None
    segundos: float = 0.0


def carregar(caminho: Path | str = PAINEL_CSV, meses_teste: int = MESES_TESTE) -> Dados:
    p = pd.read_csv(caminho, dtype={"equipe": str, "distrito": str})
    p = p[p[ALVO].notna()].reset_index(drop=True)
    X = p.drop(columns=NAO_FEATURES)
    meta = p[["equipe", "mes", "mes_alvo", "distrito", "comp_t"]].copy()
    alvos = sorted(meta["mes_alvo"].unique())
    if len(alvos) <= meses_teste + 1:
        raise ValueError("Meses insuficientes: sao necessarios ao menos 2 meses de treino para a validacao cruzada temporal.")
    teste_meses, treino_meses = alvos[-meses_teste:], alvos[:-meses_teste]
    em_teste = meta["mes_alvo"].isin(teste_meses).to_numpy()
    treino, teste = np.where(~em_teste)[0], np.where(em_teste)[0]
    folds = []
    for i in range(1, len(treino_meses)):               # treina em [0..i-1] e valida em i
        ate = meta["mes_alvo"].isin(treino_meses[:i]).to_numpy()
        val = (meta["mes_alvo"] == treino_meses[i]).to_numpy()
        folds.append((np.where(ate)[0], np.where(val)[0]))
    return Dados(X, p[ALVO].astype(int).to_numpy(), meta, treino, teste, folds, treino_meses, teste_meses)


def _pipe(clf, escalar: bool = False) -> Pipeline:
    etapas = [("imp", SimpleImputer(strategy="median"))] + ([("esc", StandardScaler())] if escalar else []) + [("clf", clf)]
    return Pipeline(etapas)


def candidatos(rapido: bool = False) -> list[Candidato]:
    n = (lambda k: max(2, k // 5)) if rapido else (lambda k: k)
    return [
        Candidato("KNN", "lista", _pipe(KNeighborsClassifier(), escalar=True),
                  {"clf__n_neighbors": [5, 11, 21, 41, 81], "clf__weights": ["uniform", "distance"], "clf__p": [1, 2]}, "grid"),
        Candidato("Árvore de Decisão", "lista", _pipe(DecisionTreeClassifier(random_state=SEMENTE)),
                  {"clf__max_depth": [2, 3, 4, 6, 8], "clf__min_samples_leaf": [5, 20, 50]}, "grid"),
        Candidato("Random Forest", "lista", _pipe(RandomForestClassifier(random_state=SEMENTE, n_jobs=-1)),
                  {"clf__n_estimators": [100, 200, 300], "clf__max_depth": [3, 5, 8, None], "clf__min_samples_leaf": [1, 5, 10, 20],
                   "clf__max_features": ["sqrt", 0.5]}, "random", n(15)),
        Candidato("AdaBoost", "lista", _pipe(AdaBoostClassifier(estimator=DecisionTreeClassifier(max_depth=1), random_state=SEMENTE)),
                  {"clf__n_estimators": [50, 100, 200], "clf__learning_rate": [0.03, 0.1, 0.3, 1.0],
                   "clf__estimator__max_depth": [1, 2, 3]}, "random", n(10)),
        Candidato("Regressão logística", "extra", _pipe(LogisticRegression(max_iter=2000), escalar=True),
                  {"clf__C": [0.01, 0.1, 1, 10, 100]}, "grid"),
        Candidato("Gradient boosting", "extra", _pipe(HistGradientBoostingClassifier(random_state=SEMENTE)),
                  {"clf__max_depth": [2, 3, 4], "clf__learning_rate": [0.03, 0.05, 0.1], "clf__max_iter": [100, 200, 300],
                   "clf__min_samples_leaf": [10, 20, 40]}, "random", n(10)),
    ]


def auc_com_ic(y: np.ndarray, score: np.ndarray, equipes: np.ndarray, n_boot: int = 300, semente: int = SEMENTE) -> tuple[float, float, float]:
    """AUC e IC95% por bootstrap POR EQUIPE (sorteia equipes inteiras com reposicao)."""
    rng = np.random.default_rng(semente)
    ids = pd.unique(equipes)
    por_equipe = {e: np.where(equipes == e)[0] for e in ids}
    aucs = []
    for _ in range(n_boot):
        idx = np.concatenate([por_equipe[e] for e in rng.choice(ids, size=len(ids), replace=True)])
        if len(np.unique(y[idx])) == 2:
            aucs.append(roc_auc_score(y[idx], score[idx]))
    return float(roc_auc_score(y, score)), float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))


def comparar(dados: Dados | None = None, rapido: bool = False, n_boot: int = 300) -> Resultado:
    inicio = time.time()
    d = dados or carregar()
    Xtr, ytr = d.X.iloc[d.treino], d.y[d.treino]
    # folds em posicoes relativas ao treino
    pos = {g: i for i, g in enumerate(d.treino)}
    folds = [(np.array([pos[i] for i in a]), np.array([pos[i] for i in b])) for a, b in d.folds]
    cv_rows, busca_rows, melhores, estimadores = [], [], [], {}

    for c in candidatos(rapido):
        # 1) hiperparametros padrao, so para ver o ponto de partida
        r = cross_validate(c.estimador, Xtr, ytr, cv=folds, scoring=SCORING)
        cv_rows.append({"modelo": c.nome, "familia": c.familia, "auc_medio": r["test_auc"].mean(), "auc_desvio": r["test_auc"].std(),
                        "pr_auc_medio": r["test_pr_auc"].mean(), **{f"auc_fold{i + 1}": v for i, v in enumerate(r["test_auc"])}})
        # 2) busca sobre os mesmos folds
        if c.busca == "grid":
            s = GridSearchCV(c.estimador, c.espaco, cv=folds, scoring=SCORING, refit="auc")
        else:
            s = RandomizedSearchCV(c.estimador, c.espaco, n_iter=c.n_iter, cv=folds, scoring=SCORING, refit="auc", random_state=SEMENTE)
        s.fit(Xtr, ytr)
        res = pd.DataFrame(s.cv_results_)
        for i, linha in res.iterrows():
            busca_rows.append({"modelo": c.nome, "busca": c.busca, "params": {k.replace("clf__", ""): v for k, v in linha["params"].items()},
                               "auc_medio": linha["mean_test_auc"], "auc_desvio": linha["std_test_auc"],
                               "pr_auc_medio": linha["mean_test_pr_auc"], "ranking": int(linha["rank_test_auc"])})
        melhores.append({"modelo": c.nome, "familia": c.familia, "busca": c.busca, "combinacoes": len(res),
                         "params": {k.replace("clf__", ""): v for k, v in s.best_params_.items()},
                         "auc_cv": float(s.best_score_), "auc_cv_desvio": float(res.loc[s.best_index_, "std_test_auc"]),
                         "pr_auc_cv": float(res.loc[s.best_index_, "mean_test_pr_auc"])})
        estimadores[c.nome] = s.best_estimator_            # ja reajustado no treino inteiro (refit)

    melhores = pd.DataFrame(melhores).sort_values("auc_cv", ascending=False).reset_index(drop=True)
    escolhido = melhores.loc[0, "modelo"]

    # 3) holdout temporal (so agora o teste e usado)
    Xte, yte = d.X.iloc[d.teste], d.y[d.teste]
    mte = d.meta.iloc[d.teste].reset_index(drop=True)
    equipes = mte["equipe"].to_numpy()
    mediana = lambda col: Xte[col].fillna(Xte[col].median()).to_numpy()
    scores = {"Prevalência (sem informação)": (np.full(len(yte), ytr.mean()), "baseline"),
              "Persistência: risco = 1 − índice do último mês": (1 - mediana("comp_t"), "baseline"),
              "Média histórica: risco = 1 − média até o mês": (1 - mediana("comp_hist"), "baseline")}
    for nome, est in estimadores.items():
        scores[nome] = (est.predict_proba(Xte)[:, 1], "escolhido" if nome == escolhido else "modelo")
    linhas = []
    for nome, (s, tipo) in scores.items():
        base = _linha(nome, mte, yte, s, tipo)
        auc, lo, hi = auc_com_ic(yte, np.asarray(s, float), equipes, n_boot=n_boot)
        linhas.append({**base, "auc_ic_baixo": lo, "auc_ic_alto": hi, "brier": brier_score_loss(yte, np.clip(s, 0, 1)) if tipo != "baseline" else np.nan})
    holdout = pd.DataFrame(linhas)
    return Resultado(pd.DataFrame(cv_rows), pd.DataFrame(busca_rows), melhores, holdout, estimadores, escolhido, d, time.time() - inicio)


# ------------------------------------------------------------------ MLflow
def _tipos_confiaveis(modelo) -> list[str]:
    """Tipos que o skops precisa confiar para abrir ESTE modelo (treinado aqui, nao vindo de arquivo externo)."""
    from skops.io import dumps, get_untrusted_types
    return list(get_untrusted_types(data=dumps(modelo)))


def registrar_mlflow(r: Resultado) -> dict:
    """Grava a comparacao em TRES experimentos do MLflow (validacao cruzada, busca, holdout) e registra o melhor modelo."""
    import mlflow.sklearn
    from mlflow.models import infer_signature
    from src.ml import rastreio
    d = r.dados
    comuns = {"semente": SEMENTE, "capacidade": CAPACIDADE, "meses_treino": ",".join(d.meses_treino), "meses_teste": ",".join(d.meses_teste),
              "n_treino": len(d.treino), "n_teste": len(d.teste), "n_folds_temporais": len(d.folds)}

    mlflow = rastreio.configurar(EXP_CV)
    for _, l in r.cv_padrao.iterrows():
        with mlflow.start_run(run_name=f"{l['modelo']} (padrão)"):
            mlflow.set_tags({"etapa": "validacao-cruzada", "familia": l["familia"]})
            mlflow.log_params({**comuns, "modelo": l["modelo"], "hiperparametros": "padrão", "validacao": "janela expansível temporal"})
            mlflow.log_metrics({k: float(v) for k, v in l.items() if isinstance(v, (int, float, np.floating)) and pd.notna(v)})

    mlflow = rastreio.configurar(EXP_BUSCA)
    for nome, grupo in r.busca.groupby("modelo", sort=False):
        with mlflow.start_run(run_name=f"busca · {nome}") as pai:
            mlflow.set_tags({"etapa": "busca-hiperparametros", "busca": grupo["busca"].iloc[0]})
            mlflow.log_params({**comuns, "modelo": nome, "combinacoes": len(grupo)})
            melhor = r.melhores[r.melhores["modelo"] == nome].iloc[0]
            mlflow.log_metrics({"melhor_auc_cv": melhor["auc_cv"], "melhor_pr_auc_cv": melhor["pr_auc_cv"]})
            for _, l in grupo.iterrows():
                with mlflow.start_run(run_name=f"{nome} #{l['ranking']}", nested=True):
                    mlflow.log_params({k: str(v) for k, v in l["params"].items()})
                    mlflow.log_metrics({"auc_medio": l["auc_medio"], "auc_desvio": l["auc_desvio"], "pr_auc_medio": l["pr_auc_medio"]})

    mlflow = rastreio.configurar(EXP_HOLDOUT)
    exemplo = d.X.iloc[d.teste].head(5)
    run_ids = {}
    for _, l in r.holdout.iterrows():
        nome = l["modelo"]
        with mlflow.start_run(run_name=nome) as run:
            mlflow.set_tags({"etapa": "holdout", "tipo": l["tipo"], "escolhido_pela_cv": str(nome == r.escolhido)})
            mlflow.log_params({**comuns, "modelo": nome})
            mlflow.log_metrics({k: float(v) for k, v in l.items() if isinstance(v, (int, float, np.floating)) and pd.notna(v)})
            if nome in r.estimadores:
                melhor = r.melhores[r.melhores["modelo"] == nome].iloc[0]
                mlflow.log_params({f"melhor_{k}": str(v) for k, v in melhor["params"].items()})
                mlflow.log_metric("auc_cv", melhor["auc_cv"])
                est = r.estimadores[nome]
                assinatura = infer_signature(exemplo, est.predict_proba(exemplo)[:, 1])
                reg = MODELO_MELHOR if nome == r.escolhido else None            # so o escolhido vai ao Model Registry
                mlflow.sklearn.log_model(est, name="modelo", signature=assinatura, input_example=exemplo, registered_model_name=reg,
                                         skops_trusted_types=_tipos_confiaveis(est))
            run_ids[nome] = run.info.run_id
    return run_ids


def imprimir(r: Resultado) -> None:
    pd.set_option("display.width", 200)
    print(f"Treino {r.dados.meses_treino} ({len(r.dados.treino)} linhas) | teste {r.dados.meses_teste} ({len(r.dados.teste)}) | "
          f"{len(r.dados.folds)} folds temporais | {r.segundos:.0f}s")
    print("\nValidação cruzada (hiperparâmetros padrão):")
    print(r.cv_padrao[["modelo", "auc_medio", "auc_desvio", "pr_auc_medio"]].round(3).to_string(index=False))
    print("\nMelhor combinação por modelo (busca):")
    print(r.melhores[["modelo", "busca", "combinacoes", "auc_cv", "auc_cv_desvio", "params"]].round(3).to_string(index=False))
    print(f"\nEscolhido pela validação cruzada (antes do holdout): {r.escolhido}")
    cols = ["modelo", "tipo", "auc", "auc_ic_baixo", "auc_ic_alto", "pr_auc", f"recall_top{int(CAPACIDADE * 100)}"]
    print("\nHoldout temporal:")
    print(r.holdout[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rapido", action="store_true", help="busca menor (para teste)")
    ap.add_argument("--mlflow", action="store_true", help="registra nos experimentos do MLflow")
    a = ap.parse_args()
    resultado = comparar(rapido=a.rapido)
    imprimir(resultado)
    if a.mlflow:
        ids = registrar_mlflow(resultado)
        print(f"\nMLflow: {len(ids)} runs no experimento {EXP_HOLDOUT}; melhor modelo registrado como {MODELO_MELHOR}.")
