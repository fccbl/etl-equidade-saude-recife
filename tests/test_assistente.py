"""Assistente de perguntas (sem IA generativa): reconhecimento por palavras-chave e respostas, com dados falsos. Sem banco."""
import re
from types import SimpleNamespace

import pandas as pd
import pytest

from src.app import assistente as A


def _dados(vazio_risco=False):
    eq = pd.DataFrame({"nome_equipe": [f"EQ{i}" for i in range(12)], "unidade": ["US"] * 12, "distrito": ["01"] * 12,
                       "total_atendimentos": [100] * 11 + [5], "completude_raca_cor_pct": [90 - i * 5 for i in range(12)]})
    de = pd.DataFrame({"distrito_sanitario_codigo": ["01", "02"], "total_atendimentos": [100, 200],
                       "completude_raca_cor_pct": [70.0, 90.0], "percentual_preto_ou_pardo_observado": [50.0, 60.0],
                       "percentual_preto_ou_pardo_referencia": [55.0, 58.0],
                       "diferenca_referencia_observado_pontos_percentuais": [5.0, -2.0], "referencia_simulada": [True, False]})
    agreg = {"atendimentos": 100, "perguntou_raca": 70, "perguntou_deficiencia": 80, "atendimentos_10_mais": 90,
             "perguntou_orientacao": 45, "recusou_orientacao": 5, "perguntou_genero": 30, "recusou_genero": 3}
    mensal = pd.DataFrame([{"mes": "2026-01", **agreg}, {"mes": "2026-02", **{**agreg, "perguntou_raca": 80}}])
    pdist = pd.DataFrame({"distrito": ["01", "02"], "com_deficiencia": [10, 5], "deficiencia_base": [100, 100]})
    pred = pd.DataFrame({"posicao": [1, 2, 3], "codigo_equipe": ["a", "b", "c"], "nome_equipe": ["A", "B", "C"], "unidade": ["US"] * 3,
                         "distrito": ["01"] * 3, "probabilidade": [0.9, 0.8, 0.1], "risco_alto": [True, True, False], "comp_ultimo": [0.3] * 3})
    atual = pd.DataFrame({"descricao": ["CNES", "IBGE"], "idade_dias": [10, 400], "limite_dias": [45, 365], "situacao": ["ok", "defasado"]})
    return SimpleNamespace(
        equipes=lambda f: eq, equidade_distrital=lambda f: de, resumo=lambda f: agreg, evolucao_mensal=lambda f, p=None: mensal,
        por_distrito=lambda f: pdist, atualizacoes=lambda: atual,
        territorio=lambda f: {"unidades": 525, "equipes": 830, "esf_ativas": 415, "distritos": 8, "unidades_sem_distrito": 0},
        ml_execucao=lambda f: None if vazio_risco else {"id_execucao": 1, "mes_previsto": "2026-12", "sintetico": True},
        ml_predicoes=lambda f, i: pred)


@pytest.mark.parametrize("texto,esperado", [
    ("quais equipes têm menor preenchimento de raça/cor?", "equipes_menor"),
    ("Qual DISTRITO preenche pior?", "distritos_ranking"),
    ("pretos e pardos comparado ao censo", "pretos_pardos"),
    ("qual o risco para o próximo mês", "risco"),
    ("como evoluiu ao longo do tempo", "evolucao"),
    ("pessoas com deficiência por distrito", "deficiencia"),
    ("perguntaram orientação sexual e identidade de gênero?", "orientacao_genero"),
    ("os dados públicos estão desatualizados?", "atualizacao"),
    ("quantas unidades existem?", "territorio"),
])
def test_reconhece_a_pergunta_por_palavras_chave(texto, esperado):
    encontrada, _ = A.interpretar(texto)
    assert encontrada is not None and encontrada.id == esperado


def test_texto_sem_relacao_nao_e_reconhecido_e_sugere_perguntas_prontas():
    encontrada, sugestoes = A.interpretar("qual a receita de bolo de cenoura")
    assert encontrada is None and len(sugestoes) == 5
    assert A.interpretar("")[0] is None


def test_acento_caixa_e_plural_nao_atrapalham():
    assert A.tokens("EQUIPES") == A.tokens("equipe") and A.tokens("Médico") == A.tokens("medico")


def test_texto_digitado_nunca_vira_sql():
    """O assistente so escolhe entre consultas prontas: um texto malicioso nao chega ao banco."""
    chamadas = []
    d = SimpleNamespace(**{n: (lambda *a, **k: chamadas.append(n)) for n in ("equipes", "equidade_distrital")})
    encontrada, _ = A.interpretar("'; DROP TABLE atendimento; --")
    assert encontrada is None and chamadas == []


def test_todas_as_perguntas_prontas_respondem_com_texto_e_tabela():
    d = _dados()
    for p in A.PERGUNTAS:
        r = A.responder(p, d, "mock")
        assert r.texto and not r.vazia and len(r.tabela) > 0, p.id
        if r.grafico:
            _, x, y, _ = r.grafico
            assert x in r.tabela.columns and y in r.tabela.columns, p.id


def test_equipes_menor_respeita_o_minimo_de_atendimentos_e_limita_a_10():
    r = A.responder(A.POR_ID["equipes_menor"], _dados(), "mock")
    assert len(r.tabela) == 10 and "EQ11" not in set(r.tabela["Equipe"])        # EQ11 tem so 5 atendimentos
    assert r.tabela["Raça/cor (%)"].is_monotonic_increasing


def test_risco_sem_modelo_responde_que_nao_ha_execucao():
    r = A.responder(A.POR_ID["risco"], _dados(vazio_risco=True), "mock")
    assert r.vazia and "não há modelo" in r.texto.lower()


def test_pretos_pardos_avisa_quando_a_referencia_e_simulada():
    assert "simulada" in A.responder(A.POR_ID["pretos_pardos"], _dados(), "mock").texto


def test_perguntas_de_territorio_e_atualizacao_nao_exigem_atendimentos():
    assert not A.POR_ID["territorio"].exige_atendimentos and not A.POR_ID["atualizacao"].exige_atendimentos
    assert all(p.exige_atendimentos for p in A.PERGUNTAS if p.id not in ("territorio", "atualizacao"))


# ---- linguagem neutra: o que precisa de atencao e o que esta dentro do esperado (sem "melhor"/"pior") ----
JUIZO = re.compile(r"\b(melhor|melhores|pior|piores|melhora\w*|piora\w*)\b", re.IGNORECASE)


def test_perguntas_e_respostas_nao_usam_melhor_nem_pior():
    d = _dados()
    for p in A.PERGUNTAS:
        r = p.executar(d, "mock")
        assert not JUIZO.search(p.titulo + " " + r.texto), p.id


def test_distritos_diz_quais_precisam_de_atencao_e_quais_estao_na_faixa_alta():
    de = pd.DataFrame({"distrito_sanitario_codigo": ["01", "02", "03", "04"], "total_atendimentos": [100, 200, 150, 10],
                       "completude_raca_cor_pct": [85.0, 60.0, 40.0, 20.0]})
    r = A._distritos_ranking(SimpleNamespace(equidade_distrital=lambda f: de), "mock")
    assert "**Precisam de atenção** (abaixo de 80%): distrito 03 (40,0%) e distrito 02 (60,0%)." in r.texto
    assert "**Dentro do esperado** (80% ou mais, faixa Alta): distrito 01 (85,0%)." in r.texto
    assert "Com menos de 30 atendimentos, sem conclusão: distrito 04." in r.texto
    assert "não uma meta oficial" in r.texto
    assert r.tabela[["Distrito", "Situação"]].values.tolist() == [
        ["04", "n insuficiente"], ["03", "precisa de atenção"], ["02", "precisa de atenção"], ["01", "dentro do esperado"]]


def test_distritos_todos_de_um_lado_so_dizem_isso():
    def resposta(pcts):
        de = pd.DataFrame({"distrito_sanitario_codigo": ["01", "02"], "total_atendimentos": [100, 100], "completude_raca_cor_pct": pcts})
        return A._distritos_ranking(SimpleNamespace(equidade_distrital=lambda f: de), "mock").texto
    assert "Nenhum distrito está na faixa Alta (80% ou mais)." in resposta([60.0, 70.0])
    assert "Nenhum distrito abaixo de 80%." in resposta([85.0, 90.0])


def test_quem_pergunta_por_atencao_cai_na_pergunta_dos_distritos():
    encontrada, _ = A.interpretar("Quais distritos precisam de atenção?")
    assert encontrada is not None and encontrada.id == "distritos_ranking"
