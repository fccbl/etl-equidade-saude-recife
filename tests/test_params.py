"""Testes do modulo de parametros (aula 9). Nao precisam de banco."""
import json
from pathlib import Path

import pytest

from params import modelo_aula09 as P

RAIZ = Path(__file__).resolve().parents[1]


def test_distribuicoes_somam_um():
    P.validar_modelo()


def test_nao_ha_gay_em_perfil_feminino_nem_lesbica_em_masculino():
    assert P.PROBS_ORIENTACAO["fem"]["Gay"] == 0
    assert P.PROBS_ORIENTACAO["masc"]["Lésbica"] == 0


def test_valores_da_aula9():
    # slide 14 da aula 9
    assert P.PROBS_GENERO["Homem cisgênero"] == pytest.approx(0.45008, abs=5e-5)
    assert P.PROBS_GENERO["Travesti"] == pytest.approx(0.00115, abs=5e-6)
    assert P.PROBS_ORIENTACAO["masc"]["Heterossexual"] == pytest.approx(0.9716, abs=5e-4)
    assert P.PROBS_ORIENTACAO["fem"]["Lésbica"] == pytest.approx(0.0129, abs=5e-4)


def test_gerar_base_reprodutivel_e_regra_sim_preenchido():
    a, b = P.gerar_base(10_000, 2026), P.gerar_base(10_000, 2026)
    assert a.equals(b)
    assert ((a["informa_orientacao_sexual"] == "Sim") == a["orientacao_sexual"].notna()).all()
    assert ((a["informa_identidade_genero"] == "Sim") == a["identidade_genero"].notna()).all()
    assert not P.gerar_base(10_000, 2027).equals(a)


def test_censo_confere_com_bronze():
    raca = json.loads(next((RAIZ / "data/bronze/ibge").glob("censo_raca_cor_*.json")).read_text(encoding="utf-8"))
    bronze = {r["D4N"]: int(r["V"]) for r in raca[1:]}
    for k, v in P.CENSO_RACA.items():
        assert bronze[k] == v
    defi = json.loads(next((RAIZ / "data/bronze/ibge").glob("censo_deficiencia_tipo_*.json")).read_text(encoding="utf-8"))
    tipos = {r["D4N"]: int(r["V"]) for r in defi[1:] if r["D2N"].startswith("Pessoas de 2 anos ou mais de idade com")}
    assert tipos["Total"] == P.POP_COM_DEFICIENCIA
    assert sum(P.CENSO_DEFICIENCIA_TIPO.values()) == sum(v for k, v in tipos.items() if k != "Total")
