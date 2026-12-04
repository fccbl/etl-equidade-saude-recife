"""Parametros estatisticos UNICOS do mock (aula 9 de Inferencia Estatistica).

Nenhuma probabilidade deve ser repetida fora deste modulo. O gerador do mock,
a validacao e os testes importam daqui.

Fontes: PNS 2019 (orientacao sexual), Censo 2022 (razao de sexo, raca/cor,
deficiencia por SIDRA) e Spizzirri et al. 2021 (trans e nao-binario).
Os dados sintetizados imitam PROPORCOES, nao pessoas (aula 9, slide 39).
"""
import numpy as np
import pandas as pd

VERSAO_PARAMETROS = "aula09-2026.2"   # .2: deficiencia sorteada pela taxa da faixa etaria (Censo 2022, SIDRA 10125)

# --------------------------------------------------------------------------
# Hipoteses nomeadas (aula 9, slide 15; H9 e H10 sao novas da v2)
# --------------------------------------------------------------------------
HIPOTESES = {
    "H1": ("Recusa de genero = recusa de orientacao", 0.034),
    "H2": ("Pessoas trans divididas 50/50 entre homens e mulheres", 0.5),
    "H3": ("Travesti = 1/3 das identidades transfemininas", 1 / 3),
    "H4": ("Genero 'Outro'", 0.001),
    "H5": ("'Outra orientacao' -> assexual/pansexual/outro", (0.4, 0.4, 0.2)),
    "H6": ("Gays e bissexuais escalam igual no Recife (fator Recife/Brasil)", 0.025 / 0.018),
    "H7": ("Nao-Binario e Outro: media dos perfis masc e fem", None),
    "H8": ("Informar genero e orientacao sao independentes", None),
    "H9": ("Proporcoes de adultos (PNS, 18+) aplicadas a quem tem 10 anos ou mais", None),
    # H10: premissa da simulacao, SEM fonte empirica (nenhum dado publico do Recife diz quem pergunta mais). O painel nao
    # mostra comparacao por profissional por causa disso; o ML e o KPI justo usam a proporcao de ACS como contexto.
    "H10": ("Tipo de profissional muda a chance de perguntar: ACS pergunta menos (efeito do cenario, -0,9 em logit no base), "
            "enfermeiro e a referencia e medico +0,2; atendimentos 60% ACS, 25% enfermeiro, 15% medico. Premissa, sem fonte empirica",
            None),
}

# H10: tipos de profissional, peso de cada um nos atendimentos e efeito fixo (logit) sobre a chance de perguntar.
# O efeito do ACS vem do cenario (src/mock_service/cenarios.py), para os cenarios variarem a forca da hipotese.
PROFISSIONAIS = ["ACS", "Enfermeiro", "Médico"]
PESO_PROFISSIONAL = [0.60, 0.25, 0.15]
EFEITO_PROFISSIONAL_FIXO = [None, 0.0, 0.2]

# --------------------------------------------------------------------------
# Referencias numericas
# --------------------------------------------------------------------------
P_NAO = HIPOTESES["H1"][1]          # PNS 2019: nao sabe 1,1% + recusou 2,3%
P_SIM = 1 - P_NAO
P_TRANS = 0.0069                    # Spizzirri et al. 2021
P_NB = 0.0119                       # Spizzirri et al. 2021
P_OUTRO = HIPOTESES["H4"][1]
P_CIS = 1 - P_TRANS - P_NB - P_OUTRO
P_MULHER = 100 / (100 + 84.9)       # Censo 2022, Recife: 84,9 homens por 100 mulheres
P_LGB_RECIFE = 0.025                # PNS 2019, Recife
FATOR_RECIFE = HIPOTESES["H6"][1] / P_SIM

IDADE_MINIMA_LGBT = 10              # regra da Secretaria / Etapa 04 (idade < 10 fica de fora)
IDADE_MINIMA_CENSO_DEFICIENCIA = 2  # base do Censo (SIDRA): 2 anos ou mais

# IBGE, Censo 2022, Recife (mesmos valores do bronze data/bronze/ibge)
CENSO_RACA = {"Branca": 578413, "Preta": 182546, "Parda": 722555, "Amarela": 2703, "Indígena": 2656}
POP_2_ANOS_OU_MAIS = 1_460_199
POP_COM_DEFICIENCIA = 122_531
P_DEFICIENCIA = POP_COM_DEFICIENCIA / POP_2_ANOS_OU_MAIS      # 8,39%
# Censo 2022, SIDRA 10125, Recife: (idade minima, idade maxima, pessoas com deficiencia / populacao da faixa).
# O Censo nao pergunta antes dos 2 anos: a faixa 0-14 usa a taxa de 2 a 14 (e o gerador so aplica de 2 anos em diante).
TAXA_DEFICIENCIA_POR_IDADE = [
    (0, 14, 7208 / 234639), (15, 19, 3861 / 95299), (20, 24, 4391 / 108834), (25, 29, 4442 / 110093),
    (30, 34, 4252 / 112006), (35, 39, 4934 / 114996), (40, 44, 6711 / 118793), (45, 49, 8733 / 105431),
    (50, 54, 10701 / 100486), (55, 59, 11343 / 93806), (60, 64, 13201 / 82654), (65, 69, 11164 / 64286),
    (70, 74, 8976 / 47239), (75, 79, 7162 / 31378), (80, 84, 6814 / 21291), (85, 89, 4617 / 11547),
    (90, 200, 4021 / 7421),
]


def taxa_deficiencia_da_idade(idades) -> np.ndarray:
    """Taxa de deficiencia (0 a 1) da faixa etaria de cada idade, vetorizada."""
    idades = np.asarray(idades)
    taxa = np.zeros(len(idades), dtype=float)
    for lo, hi, t in TAXA_DEFICIENCIA_POR_IDADE:
        taxa[(idades >= lo) & (idades <= hi)] = t
    return taxa


# SIDRA 10127 (API usada pelo extrator; enxergar = 71.402). O relatorio de validacao
# cita 71.401 (tabela 10133) - divergencia de 1 pessoa ainda nao comprovada.
CENSO_DEFICIENCIA_TIPO = {
    "Enxergar": 71_402, "Ouvir": 20_525, "Andar ou subir degraus": 45_714,
    "Pegar pequenos objetos": 23_859, "Funções mentais": 23_642,
}
# tipo do Censo -> categoria da ficha do e-SUS
TIPO_CENSO_PARA_FICHA = {
    "Enxergar": "Visual", "Ouvir": "Auditiva", "Andar ou subir degraus": "Física",
    "Pegar pequenos objetos": "Física", "Funções mentais": "Intelectual/Cognitiva",
}

# --------------------------------------------------------------------------
# Distribuicoes derivadas
# --------------------------------------------------------------------------
PROBS_GENERO = {
    "Homem cisgênero": P_CIS * (1 - P_MULHER),
    "Mulher cisgênero": P_CIS * P_MULHER,
    "Homem transgênero": P_TRANS * HIPOTESES["H2"][1],
    "Mulher transgênero": P_TRANS * HIPOTESES["H2"][1] * (1 - HIPOTESES["H3"][1]),
    "Travesti": P_TRANS * HIPOTESES["H2"][1] * HIPOTESES["H3"][1],
    "Não-Binário": P_NB,
    "Outro": P_OUTRO,
}
PERFIL_DE = {
    "Homem cisgênero": "masc", "Homem transgênero": "masc",
    "Mulher cisgênero": "fem", "Mulher transgênero": "fem", "Travesti": "fem",
    "Não-Binário": "misto", "Outro": "misto",   # H7
}
GENEROS_COM_NOME_SOCIAL = ("Homem transgênero", "Mulher transgênero", "Travesti")


def _probs_orientacao() -> dict[str, dict[str, float]]:
    f = FATOR_RECIFE
    p = {
        "masc": {"Gay": 0.014 * f, "Lésbica": 0.0, "Bissexual": 0.005 * f},
        "fem": {"Gay": 0.0, "Lésbica": 0.009 * f, "Bissexual": 0.008 * f},
    }
    p["misto"] = {c: (p["masc"][c] + p["fem"][c]) / 2 for c in p["masc"]}        # H7
    outra = 0.0004 / P_SIM, 0.0004 / P_SIM, 0.0002 / P_SIM                     # H5 (PNS: outra = 0,1%)
    for d in p.values():
        d["Assexual"], d["Pansexual"], d["Outro"] = outra
        d["Heterossexual"] = 1 - sum(d.values())
    return p


PROBS_ORIENTACAO = _probs_orientacao()
PROBS_RACA = {k: v / sum(CENSO_RACA.values()) for k, v in CENSO_RACA.items()}
_soma_def = sum(CENSO_DEFICIENCIA_TIPO.values())
PROBS_DEFICIENCIA_TIPO = {k: v / _soma_def for k, v in CENSO_DEFICIENCIA_TIPO.items()}  # um tipo por pessoa

CATEGORIAS_GENERO = list(PROBS_GENERO)
CATEGORIAS_ORIENTACAO = ["Heterossexual", "Gay", "Lésbica", "Bissexual", "Assexual", "Pansexual", "Outro"]


def validar_modelo() -> None:
    """Primeiro teste automatico do modelo: toda distribuicao soma 1 (aula 9, slide 14)."""
    assert abs(sum(PROBS_GENERO.values()) - 1) < 1e-9
    for perfil, d in PROBS_ORIENTACAO.items():
        assert abs(sum(d.values()) - 1) < 1e-9, perfil
        assert all(v >= 0 for v in d.values()), perfil
    assert abs(sum(PROBS_RACA.values()) - 1) < 1e-9
    assert abs(sum(PROBS_DEFICIENCIA_TIPO.values()) - 1) < 1e-9


def sortear_genero_orientacao(rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Sorteia genero e, condicionada ao perfil do genero, a orientacao (aula 9, celulas 4 a 8).

    O genero e sorteado para todos so para escolher o perfil; quem nao informa o
    campo recebe NULL depois (o sorteio nao e gravado).
    """
    genero = rng.choice(CATEGORIAS_GENERO, size=n, p=list(PROBS_GENERO.values()))
    perfil = pd.Series(genero).map(PERFIL_DE).to_numpy()
    orientacao = np.empty(n, dtype=object)
    for nome, probs in PROBS_ORIENTACAO.items():
        m = perfil == nome
        orientacao[m] = rng.choice(list(probs), size=int(m.sum()), p=list(probs.values()))
    return genero, orientacao


def gerar_base(n: int, seed: int) -> pd.DataFrame:
    """Base da aula 9 (4 colunas, populacao). Mesma semente => mesma base."""
    rng = np.random.default_rng(seed)
    opc, p_sn = ["Sim", "Não"], [P_SIM, P_NAO]
    inf_g = rng.choice(opc, size=n, p=p_sn)
    gen, ori = sortear_genero_orientacao(rng, n)
    inf_o = rng.choice(opc, size=n, p=p_sn)
    return pd.DataFrame({
        "informa_orientacao_sexual": inf_o,
        "orientacao_sexual": pd.Series(ori).where(inf_o == "Sim"),
        "informa_identidade_genero": inf_g,
        "identidade_genero": pd.Series(gen).where(inf_g == "Sim"),
    })


def referencias_orientacao() -> dict[str, float]:
    """Proporcao esperada de cada orientacao entre quem informa (mistura dos perfis)."""
    peso = {
        "masc": PROBS_GENERO["Homem cisgênero"] + PROBS_GENERO["Homem transgênero"],
        "fem": PROBS_GENERO["Mulher cisgênero"] + PROBS_GENERO["Mulher transgênero"] + PROBS_GENERO["Travesti"],
        "misto": P_NB + P_OUTRO,
    }
    return {c: sum(peso[k] * PROBS_ORIENTACAO[k][c] for k in peso) for c in CATEGORIAS_ORIENTACAO}


def referencias_deficiencia() -> dict[str, float]:
    """Proporcao esperada por tipo do Censo, na populacao de 2 anos ou mais."""
    return {c: P_DEFICIENCIA * p for c, p in PROBS_DEFICIENCIA_TIPO.items()}


validar_modelo()
