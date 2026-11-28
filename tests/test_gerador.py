"""Testes do gerador de mock. Nao precisam de banco: usam equipes ficticias."""
import numpy as np
import pandas as pd
import pytest

from src.mock_service.gerador import gerar
from src.mock_service.validacao import validar


@pytest.fixture(scope="module")
def equipes():
    n = 414
    return pd.DataFrame({
        "codigo_equipe": [f"{i:010d}" for i in range(n)],
        "cnes_unidade": [f"{i // 3:07d}" for i in range(n)],
        "distrito_sanitario_codigo": [f"{(i % 8) + 1:02d}" for i in range(n)],
    })


@pytest.fixture(scope="module")
def base(equipes):
    return gerar(equipes, "base", seed=2026)


def test_reprodutivel(equipes, base):
    outra = gerar(equipes.sample(frac=1, random_state=1), "base", seed=2026)   # ordem de entrada nao importa
    pd.testing.assert_frame_equal(base.atendimentos, outra.atendimentos)
    assert not gerar(equipes, "base", seed=7).atendimentos.equals(base.atendimentos)


def test_volume_compativel_com_v1(base):
    assert 50_000 < len(base.atendimentos) < 60_000   # 414 equipes x 8 meses x ~16,5


def test_regra_idade_menor_que_10(base):
    a = base.atendimentos
    menores = a[a["idade"] < 10]
    assert len(menores) > 0
    for c in ("deseja_informar_orientacao_sexual", "orientacao_sexual",
              "deseja_informar_identidade_genero", "identidade_genero", "nome_social"):
        assert menores[c].isna().all()


def test_regra_sim_implica_preenchido(base):
    a = base.atendimentos
    for deseja, cat in (("deseja_informar_orientacao_sexual", "orientacao_sexual"),
                        ("deseja_informar_identidade_genero", "identidade_genero")):
        assert (a[cat].notna() == (a[deseja] == True)).all()          # noqa: E712
    assert not ((a["identidade_genero"] == "Mulher cisgênero") & (a["orientacao_sexual"] == "Gay")).any()
    assert not ((a["identidade_genero"] == "Homem cisgênero") & (a["orientacao_sexual"] == "Lésbica")).any()


def test_deficiencia_so_a_partir_de_2_anos(base):
    a = base.atendimentos
    assert not ((a["idade"] < 2) & (a["tem_deficiencia"] == True)).any()   # noqa: E712


def test_travesti_aparece(base):
    assert (base.atendimentos["identidade_genero"] == "Travesti").sum() > 0


def test_acs_preenche_menos(base):
    a = base.atendimentos
    taxa = a.groupby("profissional_tipo")["raca_cor"].apply(lambda s: s.notna().mean())
    assert taxa["ACS"] < taxa["Enfermeiro"] < taxa["Médico"] + 0.02


def test_preenchimento_desigual_entre_equipes(base):
    a = base.atendimentos
    por_eq = a.groupby("codigo_equipe")["deseja_informar_orientacao_sexual"].apply(lambda s: s.notna().mean())
    assert por_eq.std() > 0.05


def test_cenario_base_dentro_da_tolerancia(base):
    # IC de 99% so para evitar alarme falso: com ~30 testes, cerca de 1,5 cairia fora de um IC de 95% por acaso.
    testes, globais = validar(base.atendimentos, confianca=0.99)
    fora = testes[~testes["dentro_tolerancia"]]
    assert fora.empty, fora[["variavel", "categoria", "referencia", "estimativa", "dif_pp"]].to_string()
    assert (globais["p_valor"] > 0.001).all(), globais.to_string()


def test_anomalia_d03(equipes):
    a = gerar(equipes, "anomalia_d03", seed=2026).atendimentos
    amarela = a.groupby("distrito_sanitario_codigo")["raca_cor"].apply(lambda s: (s == "Amarela").sum() / s.notna().sum())
    assert amarela["03"] > 0.3
    assert amarela.drop("03").max() < 0.02


def test_equipe_com_salto(equipes):
    a = gerar(equipes, "equipe_com_salto", seed=2026).atendimentos
    a = a.assign(mes=a["data_hora_atendimento"].dt.month)
    a = a[a["idade"] >= 10]
    taxa = a.groupby(["codigo_equipe", a["mes"] >= 6])["deseja_informar_orientacao_sexual"].apply(lambda s: s.notna().mean())
    ganho = (taxa.xs(True, level=1) - taxa.xs(False, level=1)).sort_values()
    assert ganho.iloc[-1] > 0.5 and ganho.iloc[-2] < 0.35      # uma equipe destoa


def test_validacao_pela_view_equivale_a_validacao_direta(base):
    """A validacao a partir das colunas da view (categorias da ficha) concorda com a direta nos campos comuns."""
    from src.mock_service.validacao import preparar_da_view
    a = base.atendimentos.assign(deficiencia_tipo=lambda d: d["tem_deficiencia"].map(
        lambda t: None if pd.isna(t) else "Nenhuma" if not t else "x")).copy()
    a["deficiencia_tipo"] = [f if not pd.isna(t) and t else x for f, t, x in
                             zip(base.atendimentos["deficiencia_ficha"], base.atendimentos["tem_deficiencia"], a["deficiencia_tipo"])]
    direto, _ = validar(base.atendimentos)
    via_view, glob = validar(preparar_da_view(a.drop(columns=["deficiencia_censo"])))
    comuns = direto[direto["variavel"] != "Deficiência"].reset_index(drop=True)
    pd.testing.assert_frame_equal(comuns, via_view[via_view["variavel"] != "Deficiência"].reset_index(drop=True))
    fichas = via_view[via_view["variavel"] == "Deficiência"]
    assert set(fichas["categoria"]) == {"Alguma deficiência", "Visual", "Auditiva", "Física", "Intelectual/Cognitiva"}
    assert glob["variavel"].str.contains("categorias da ficha").any()


def test_deficiencia_cresce_com_a_idade_como_no_censo(base):
    d = base.atendimentos
    d = d[d["tem_deficiencia"].notna() & (d["idade"] >= 2)]
    por_faixa = d.groupby(pd.cut(d["idade"], [1, 14, 39, 59, 79, 200]), observed=True)["tem_deficiencia"].apply(lambda s: s.astype(bool).mean())
    assert por_faixa.is_monotonic_increasing, por_faixa.to_dict()
    assert por_faixa.iloc[0] < 0.06 and por_faixa.iloc[-1] > 0.25          # ~3% ate os 14 anos; mais de 1 em 4 depois dos 80


def test_taxa_de_deficiencia_por_idade_cobre_todas_as_idades():
    from params import modelo_aula09 as P
    t = P.taxa_deficiencia_da_idade(np.arange(0, 121))
    assert (t > 0).all() and abs(t[0] - 7208 / 234639) < 1e-12 and abs(t[100] - 4021 / 7421) < 1e-12
    assert P.VERSAO_PARAMETROS == "aula09-2026.2"


def test_validacao_da_deficiencia_usa_a_referencia_da_idade(base):
    # so idosos: a taxa esperada e a da faixa deles, nao os 8,39% do municipio inteiro
    from params import modelo_aula09 as P
    a = base.atendimentos
    idosos = a[a["idade"] >= 70]
    testes, _ = validar(idosos)
    geral = testes[(testes["variavel"] == "Deficiência") & (testes["categoria"] == "Alguma deficiência")].iloc[0]
    esperado = P.taxa_deficiencia_da_idade(idosos[idosos["tem_deficiencia"].notna()]["idade"]).mean()
    assert geral["referencia"] == pytest.approx(esperado) and esperado > 0.2
    assert geral["p_valor"] > 0.001 and geral["dentro_tolerancia"]
