"""
Projeto Equidade em Saúde no Recife
03 · Testes de validação dos dados sintéticos (seções 3 a 5 do relatório)

Para cada valor de referência:
  * estimativa (proporção na base) e n;
  * IC 95% de Wilson;
  * teste z para uma proporção, bilateral (H0: p = p0), α = 0,05;
  * tolerância: referência >= 5%  -> diferença de até 1 ponto percentual;
                referência <  5%  -> p0 dentro do IC 95% da estimativa.
Para cada variável: qui-quadrado de aderência (H0: a distribuição segue a
referência; gl = k - 1).

As contagens abaixo vêm da branch ajuste-proporcoes-aula9 (Neon), com:
  SELECT <coluna>, count(*) FROM mock_pec_atendimentos
   WHERE <coluna> IS NOT NULL GROUP BY 1;
Para rodar com outras contagens, troque os números da seção "Contagens".

Requisitos: Python 3 com scipy e numpy  (pip install scipy numpy)
Uso:        python 03_testes_validacao.py
"""
import math
import numpy as np
from scipy import stats

ALFA = 0.05

# =====================================================================
# Valores de referência
# =====================================================================
# Material da aula 9 (Marco Mialaret, Inferência Estatística, CESAR School)
P_NAO_INFORMA = 0.034                 # PNS 2019: não sabe 1,1% + recusou 2,3% (H1)
P_TRANS, P_NB, P_OUTRO = 0.0069, 0.0119, 0.001   # Spizzirri et al. (2021); H2 a H4
P_MULHER = 100 / (100 + 84.9)         # razão de sexo do Censo 2022 no Recife
P_CIS = 1 - P_TRANS - P_NB - P_OUTRO
P_LGB = 0.025                         # LGB no Recife (PNS 2019 escalada)

REF_GENERO = {
    "Homem cisgênero":  P_CIS * (1 - P_MULHER),
    "Mulher cisgênero": P_CIS * P_MULHER,
    "Homem trans":      P_TRANS / 2,          # H2: 50/50
    "Mulher trans":     P_TRANS / 2 * 2 / 3,  # H3: travesti = 1/3 das transfemininas
    "Travesti":         P_TRANS / 2 / 3,
    "Não-binário":      P_NB,
    "Outro":            P_OUTRO,
}

# Orientação condicional ao perfil de gênero (PNS 2019 por sexo, ×1,39 / 0,966)
F = (0.025 / 0.018) / 0.966
PS = 0.966
ORIENT = {
    "masc": {"Gay": 0.014 * F, "Lésbica": 0.0, "Bissexual": 0.005 * F},
    "fem":  {"Gay": 0.0, "Lésbica": 0.009 * F, "Bissexual": 0.008 * F},
}
ORIENT["misto"] = {c: (ORIENT["masc"][c] + ORIENT["fem"][c]) / 2 for c in ORIENT["masc"]}
for d in ORIENT.values():
    d.update({"Assexual": 0.0004 / PS, "Pansexual": 0.0004 / PS, "Outro": 0.0002 / PS})  # H5: 40/40/20
    d["Heterossexual"] = 1 - sum(d.values())
PESO_PERFIL = {   # peso de cada perfil entre quem informa a orientação
    "masc":  REF_GENERO["Homem cisgênero"] + REF_GENERO["Homem trans"],
    "fem":   REF_GENERO["Mulher cisgênero"] + REF_GENERO["Mulher trans"] + REF_GENERO["Travesti"],
    "misto": P_NB + P_OUTRO,
}
CATS_ORIENT = ["Heterossexual", "Gay", "Lésbica", "Bissexual", "Assexual", "Pansexual", "Outro"]
REF_ORIENT = {c: sum(PESO_PERFIL[k] * ORIENT[k][c] for k in ORIENT) for c in CATS_ORIENT}

# IBGE, Censo 2022: população residente do Recife por cor ou raça
CENSO_RACA = {"Branca": 578413, "Preta": 182546, "Parda": 722555, "Amarela": 2703, "Indígena": 2656}
TOTAL_RACA = sum(CENSO_RACA.values())
REF_RACA = {c: v / TOTAL_RACA for c, v in CENSO_RACA.items()}

# IBGE, Censo 2022, SIDRA 10125 (total) e 10133 (por tipo), Recife, 2 anos ou mais
P_DEF = 122531 / 1460199
CENSO_DEF_TIPO = {"Enxergar": 71401, "Andar ou subir degraus": 45714,
                  "Pegar pequenos objetos": 23859, "Funções mentais": 23642, "Ouvir": 20525}
SOMA_TIPOS = sum(CENSO_DEF_TIPO.values())
REF_DEF = {c: P_DEF * v / SOMA_TIPOS for c, v in CENSO_DEF_TIPO.items()}  # um tipo por pessoa

# =====================================================================
# Contagens na base (branch ajuste-proporcoes-aula9)
# =====================================================================
NAO_GENERO, PERGUNTADOS_GENERO = 676, 20597
NAO_ORIENT, PERGUNTADOS_ORIENT = 688, 20893
OBS_GENERO = {"Homem cisgênero": 8966, "Mulher cisgênero": 10573, "Homem trans": 66,
              "Mulher trans": 51, "Travesti": 20, "Não-binário": 220, "Outro": 25}
OBS_ORIENT = {"Heterossexual": 19671, "Gay": 175, "Lésbica": 145, "Bissexual": 191,
              "Assexual": 9, "Pansexual": 9, "Outro": 5}
OBS_RACA = {"Branca": 14128, "Preta": 4633, "Parda": 17658, "Amarela": 64, "Indígena": 73}
OBS_DEF = {"Enxergar": 1188, "Andar ou subir degraus": 761, "Pegar pequenos objetos": 406,
           "Funções mentais": 419, "Ouvir": 331}
OBS_SEM_DEF = 34815

# =====================================================================
# Testes
# =====================================================================
def pct(x, casas=2):
    return f"{100 * x:.{casas}f}%".replace(".", ",")

linhas = []

def teste_proporcao(variavel, categoria, k, n, p0, casas=2):
    """Teste z bilateral para uma proporção, IC de Wilson e tolerância."""
    p_hat = k / n
    z = (p_hat - p0) / math.sqrt(p0 * (1 - p0) / n)
    p_valor = 2 * stats.norm.sf(abs(z))
    ic = stats.binomtest(k, n, p0).proportion_ci(confidence_level=0.95, method="wilson")
    dif = p_hat - p0
    dentro = abs(dif) <= 0.01 if p0 >= 0.05 else (ic.low <= p0 <= ic.high)
    linhas.append([variavel, categoria, pct(p0, casas), pct(p_hat, casas), f"{n:,}".replace(",", "."),
                   f"[{pct(ic.low, casas)}; {pct(ic.high, casas)}]", f"z = {z:.2f}".replace(".", ","),
                   f"{p_valor:.3f}".replace(".", ","), "Rejeita H0" if p_valor < ALFA else "Não rejeita H0",
                   f"{100 * dif:+.{2 if p0 >= 0.05 else 3}f} p.p.".replace(".", ",", 1),
                   "Dentro" if dentro else "Fora"])

globais = []

def qui_quadrado(variavel, observados, referencia):
    """Qui-quadrado de aderência."""
    obs = np.array(observados, float)
    p = np.array(referencia, float)
    esperados = p / p.sum() * obs.sum()
    r = stats.chisquare(obs, esperados)
    globais.append([variavel, f"{int(obs.sum()):,}".replace(",", "."), len(obs) - 1,
                    f"{r.statistic:.2f}".replace(".", ","), f"{r.pvalue:.3f}".replace(".", ","),
                    "Rejeita H0" if r.pvalue < ALFA else "Não rejeita H0",
                    f"{esperados.min():.1f}".replace(".", ",")])

# 1. "Deseja informar?"
teste_proporcao("Informa gênero", "Não", NAO_GENERO, PERGUNTADOS_GENERO, P_NAO_INFORMA)
teste_proporcao("Informa orientação", "Não", NAO_ORIENT, PERGUNTADOS_ORIENT, P_NAO_INFORMA)

# 2. Identidade de gênero
n_g = sum(OBS_GENERO.values())
for c, k in OBS_GENERO.items():
    teste_proporcao("Identidade de gênero", c, k, n_g, REF_GENERO[c], 3)
qui_quadrado("Identidade de gênero (7 categorias)",
             list(OBS_GENERO.values()), [REF_GENERO[c] for c in OBS_GENERO])

# 3. Orientação sexual (assexual, pansexual e outro juntos: raras demais)
n_o = sum(OBS_ORIENT.values())
raras = ["Assexual", "Pansexual", "Outro"]
for c in ["Heterossexual", "Gay", "Lésbica", "Bissexual"]:
    teste_proporcao("Orientação sexual", c, OBS_ORIENT[c], n_o, REF_ORIENT[c])
teste_proporcao("Orientação sexual", "Assexual, pansexual ou outro",
                sum(OBS_ORIENT[c] for c in raras), n_o, sum(REF_ORIENT[c] for c in raras), 3)
lgb = OBS_ORIENT["Gay"] + OBS_ORIENT["Lésbica"] + OBS_ORIENT["Bissexual"]
teste_proporcao("Orientação sexual", "LGB (entre todos os perguntados)", lgb, PERGUNTADOS_ORIENT, P_LGB)
qui_quadrado("Orientação sexual (5 grupos)",
             [OBS_ORIENT[c] for c in ["Heterossexual", "Gay", "Lésbica", "Bissexual"]] + [sum(OBS_ORIENT[c] for c in raras)],
             [REF_ORIENT[c] for c in ["Heterossexual", "Gay", "Lésbica", "Bissexual"]] + [sum(REF_ORIENT[c] for c in raras)])

# 4. Raça/cor
n_r = sum(OBS_RACA.values())
for c, k in OBS_RACA.items():
    teste_proporcao("Raça/cor", c, k, n_r, REF_RACA[c])
teste_proporcao("Raça/cor", "Negra (preta + parda)", OBS_RACA["Preta"] + OBS_RACA["Parda"], n_r,
                REF_RACA["Preta"] + REF_RACA["Parda"])
qui_quadrado("Raça/cor (5 categorias)", list(OBS_RACA.values()), [REF_RACA[c] for c in OBS_RACA])

# 5. Deficiência
n_d = sum(OBS_DEF.values()) + OBS_SEM_DEF
teste_proporcao("Deficiência", "Alguma deficiência", sum(OBS_DEF.values()), n_d, P_DEF)
for c, k in OBS_DEF.items():
    teste_proporcao("Deficiência", c, k, n_d, REF_DEF[c])
qui_quadrado("Deficiência (6 categorias)", list(OBS_DEF.values()) + [OBS_SEM_DEF],
             [REF_DEF[c] for c in OBS_DEF] + [1 - P_DEF])

# =====================================================================
# Saída
# =====================================================================
cab = ["Variável", "Categoria", "Referência", "Estimativa", "n", "IC 95% (Wilson)",
       "Estatística", "p-valor", "Decisão", "Diferença", "Tolerância"]
print("TESTES POR CATEGORIA")
print(" | ".join(cab))
for l in linhas:
    print(" | ".join(map(str, l)))
print(f"\nRejeições: {sum(l[8] == 'Rejeita H0' for l in linhas)} de {len(linhas)} "
      f"(esperado só pelo acaso: {len(linhas) * ALFA:.2f})")
print(f"Fora da tolerância: {sum(l[10] == 'Fora' for l in linhas)}")

print("\nTESTES GLOBAIS (qui-quadrado de aderência)")
print(" | ".join(["Variável", "n", "gl", "χ²", "p-valor", "Decisão", "Menor esperado"]))
for g in globais:
    print(" | ".join(map(str, g)))
