"""Ligacao Risco <-> MLflow: leitura do run no servidor (REST) e comparacao com o que a tela mostra. Sem rede: o servidor e simulado."""
import pytest

from src.app import mlflow_rastreio as M

BASE = "http://mlflow.teste"
EXPERIMENTOS = {"experiments": [{"experiment_id": "1", "name": M.EXPERIMENTO}, {"experiment_id": "2", "name": "outro"}]}
RUNS = {"runs": [
    {"info": {"run_id": "r0", "run_name": "Regressão logística (modelo principal)"}, "data": {"metrics": [], "params": []}},
    {"info": {"run_id": "r1", "run_name": "mock · prevê 2026-09"},
     "data": {"metrics": [{"key": "principal_auc", "value": 0.9626}, {"key": "principal_brier", "value": 0.0627}, {"key": "prevalencia_teste", "value": 0.194}],
              "params": [{"key": "versao_parametros", "value": "aula09-2026.1"}]}}]}


def servidor(monkeypatch, experimentos=EXPERIMENTOS, runs=RUNS):
    chamadas = []

    def falso(base, caminho, corpo):
        chamadas.append(caminho)
        return experimentos if caminho == "experiments/search" else runs
    monkeypatch.setattr(M, "_post", falso)
    M.buscar_run.clear()
    return chamadas


def test_busca_o_run_da_execucao_pelo_nome(monkeypatch):
    servidor(monkeypatch)
    run = M.buscar_run(BASE, "mock", "2026-09")
    assert run and run.run_id == "r1" and run.experimento_id == "1"
    assert run.metricas["principal_auc"] == pytest.approx(0.9626) and run.parametros["versao_parametros"] == "aula09-2026.1"


def test_sem_run_ou_sem_experimento_devolve_none(monkeypatch):
    servidor(monkeypatch)
    assert M.buscar_run(BASE, "mock", "2030-01") is None                       # outro mes previsto
    M.buscar_run.clear()
    servidor(monkeypatch, experimentos={"experiments": [{"experiment_id": "2", "name": "outro"}]})
    assert M.buscar_run(BASE, "mock", "2026-09") is None


def test_servidor_fora_do_ar_nao_quebra(monkeypatch):
    def falha(*a, **k):
        raise TimeoutError("dormindo")
    monkeypatch.setattr(M, "_post", falha)
    M.buscar_run.clear()
    assert M.buscar_run(BASE, "mock", "2026-09") is None


def test_comparacao_confere_ate_a_terceira_casa(monkeypatch):
    servidor(monkeypatch)
    run = M.buscar_run(BASE, "mock", "2026-09")
    linhas = M.comparar({"AUC": 0.963, "Brier": 0.061, "Prevalência no teste": 0.194, "Precisão (top da capacidade)": 0.7}, run)
    por = {l["Métrica"]: l for l in linhas}
    assert por["AUC"]["Confere"] and por["Prevalência no teste"]["Confere"]
    assert not por["Brier"]["Confere"]                                         # 0,061 x 0,0627: diferenca real
    assert "Precisão (top da capacidade)" not in por                           # o MLflow nao tem: nao inventa


def test_links_apontam_para_o_run_e_para_o_registry(monkeypatch):
    servidor(monkeypatch)
    run = M.buscar_run(BASE, "mock", "2026-09")
    ls = M.links(BASE, run)
    assert ls["Run desta execução"] == f"{BASE}/#/experiments/1/runs/r1" and ls["Modelos registrados"] == f"{BASE}/#/models"
    assert "Run desta execução" not in M.links(BASE, None)


def test_url_vazia_desliga(monkeypatch):
    monkeypatch.setenv("MLFLOW_PUBLIC_URL", "")
    assert M.url_base() == ""
    monkeypatch.delenv("MLFLOW_PUBLIC_URL")
    assert M.url_base() == M.URL_PADRAO


def test_falha_por_servidor_dormindo_nao_fica_em_cache(monkeypatch):
    """A 1a consulta falha (servidor acordando); a 2a, logo depois e SEM limpar o cache, tem que tentar de novo e achar o run."""
    def falha(*a, **k):
        raise TimeoutError("dormindo")
    monkeypatch.setattr(M, "_post", falha)
    M.buscar_run.clear()
    assert M.buscar_run(BASE, "mock", "2026-09") is None
    monkeypatch.setattr(M, "_post", lambda base, caminho, corpo: EXPERIMENTOS if caminho == "experiments/search" else RUNS)
    assert M.buscar_run(BASE, "mock", "2026-09") is not None
