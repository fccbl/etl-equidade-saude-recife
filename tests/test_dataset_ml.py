"""Dataset de ML (ml/data) e notebook de EDA: reproduziveis, sem identificadores e com os graficos pedidos. Nao precisam de banco."""
import json
from pathlib import Path

import pandas as pd

from ml import exportar_dataset as E

RAIZ = Path(__file__).resolve().parents[1]
NOTEBOOK = RAIZ / "ml" / "notebooks" / "01_eda.ipynb"
NOTEBOOK_MODELAGEM = RAIZ / "ml" / "notebooks" / "02_modelagem.ipynb"


def test_dataset_versionado_e_o_que_o_gerador_produz_hoje(tmp_path, monkeypatch):
    """Se o gerador ou os parametros mudarem, o dataset do repositorio precisa ser regerado (python -m ml.exportar_dataset)."""
    monkeypatch.setattr(E, "PASTA", tmp_path)
    E.exportar()
    novo = pd.read_csv(tmp_path / "painel_equipe_mes.csv", dtype={"equipe": str, "distrito": str})
    atual = pd.read_csv(RAIZ / "ml" / "data" / "painel_equipe_mes.csv", dtype={"equipe": str, "distrito": str})
    pd.testing.assert_frame_equal(novo, atual, check_exact=False, rtol=1e-9)
    a_novo = pd.read_csv(tmp_path / "atendimentos_mock.csv.gz")
    a_atual = pd.read_csv(RAIZ / "ml" / "data" / "atendimentos_mock.csv.gz")
    assert a_novo.shape == a_atual.shape and a_novo["idade"].equals(a_atual["idade"])


def test_dataset_tem_alvo_sem_vazamento_e_sem_identificadores():
    painel = pd.read_csv(RAIZ / "ml" / "data" / "painel_equipe_mes.csv", dtype={"equipe": str})
    assert "baixo_preenchimento_mes_seguinte" in painel and painel["comp_t"].notna().all()
    rotulado = painel[painel["baixo_preenchimento_mes_seguinte"].notna()]
    assert (rotulado["mes_alvo"] > rotulado["mes"]).all()                                       # o alvo e sempre de um mes depois
    sem_alvo = painel[painel["baixo_preenchimento_mes_seguinte"].isna()]
    assert set(sem_alvo["mes"]) == {painel["mes"].max()} and sem_alvo["mes_alvo"].isna().all()  # so o ultimo mes: e o que se preve
    atend = pd.read_csv(RAIZ / "ml" / "data" / "atendimentos_mock.csv.gz", nrows=5)
    assert not {c.lower() for c in atend.columns} & {"cpf", "cns", "nome", "telefone", "email", "endereco", "id_externo"}


def test_notebook_de_eda_executado_com_pelo_menos_5_graficos_e_sem_erros():
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    codigo = [c for c in nb["cells"] if c["cell_type"] == "code"]
    saidas = [o for c in codigo for o in c.get("outputs", [])]
    assert not [o for o in saidas if o.get("output_type") == "error"]
    assert sum(1 for o in saidas if "image/png" in o.get("data", {})) >= 5
    texto = "\n".join("".join(c["source"]) for c in nb["cells"])
    assert "PLACEHOLDER" not in texto and "COMPLETAR" not in texto
    assert texto.count("**Interpretação.**") >= 5                      # cada grafico vem com interpretacao


def test_notebook_de_modelagem_executado_com_graficos_interpretacoes_e_justificativa_da_validacao():
    nb = json.loads(NOTEBOOK_MODELAGEM.read_text(encoding="utf-8"))
    codigo = [c for c in nb["cells"] if c["cell_type"] == "code"]
    saidas = [o for c in codigo for o in c.get("outputs", [])]
    assert codigo and all(c.get("outputs") for c in codigo[1:2])                       # foi executado
    assert not [o for o in saidas if o.get("output_type") == "error"]
    assert sum(1 for o in saidas if "image/png" in o.get("data", {})) >= 5
    texto = "\n".join("".join(c["source"]) for c in nb["cells"])
    assert texto.count("**Interpretação.**") >= 5
    for termo in ("Leave-One-Out", "Grid Search", "Random Search", "holdout", "validação cruzada", "MLflow", "KPI justo"):
        assert termo.lower() in texto.lower(), termo
