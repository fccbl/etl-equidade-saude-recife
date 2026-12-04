"""Gerador do mock: atendimentos SINTETICOS ancorados nas equipes reais do CNES.

- Conteudo (raca, genero, orientacao, deficiencia): sorteado com params/ (aula 9).
- Preenchimento (quem pergunta cada campo): modelo logistico com efeitos latentes por
  equipe e distrito, efeito do tipo de profissional e tendencia no tempo. Isso evita
  que um classificador apenas redescubra uma taxa fixa por equipe.
- Reprodutivel: mesma semente + mesmas equipes => mesmo resultado.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from params import modelo_aula09 as P
from src.mock_service.cenarios import CENARIOS, Cenario

MESES = [f"2026-{m:02d}" for m in range(1, 9)]
PROFISSIONAIS = P.PROFISSIONAIS                      # H10 (premissa sem fonte empirica): pesos e efeitos ficam em params
PESO_PROFISSIONAL = P.PESO_PROFISSIONAL
EFEITO_PROFISSIONAL_FIXO = P.EFEITO_PROFISSIONAL_FIXO  # ACS vem do cenario
FAIXAS_IDADE = [(0, 9), (10, 17), (18, 59), (60, 95)]
PESO_IDADE = [0.12, 0.10, 0.55, 0.23]
# logit da chance base de perguntar cada campo
BASE_LOGIT = {"raca_cor": 1.4, "deficiencia": 1.5, "orientacao": 0.0, "genero": 0.0}
TENDENCIA_POR_MES = 0.06
MES_DO_SALTO = 5


@dataclass
class ResultadoMock:
    atendimentos: pd.DataFrame      # uma linha por atendimento (desnormalizado)
    microareas: pd.DataFrame        # codigo_equipe, codigo
    cenario: Cenario
    seed: int


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))


def gerar(equipes: pd.DataFrame, cenario: str = "base", seed: int = 2026,
          meses: list[str] = MESES, racas_por_distrito: dict[str, dict[str, float]] | None = None) -> ResultadoMock:
    """equipes: colunas codigo_equipe, cnes_unidade, distrito_sanitario_codigo.
    racas_por_distrito: {distrito: {raca: proporcao}}, exigido pelos cenarios com raca_territorial."""
    cfg = CENARIOS[cenario]
    if cfg.raca_territorial and not racas_por_distrito:
        raise ValueError(f"O cenario {cenario!r} exige racas_por_distrito (ver src/mock_service/territorial.py).")
    eq = equipes.sort_values("codigo_equipe").reset_index(drop=True)   # ordem fixa => reprodutivel
    rng = np.random.default_rng(seed)
    n_eq, n_mes = len(eq), len(meses)

    # ---- efeitos latentes ------------------------------------------------
    z_eq = rng.normal(0, cfg.sigma_equipe, n_eq)
    distritos = sorted(eq["distrito_sanitario_codigo"].unique())
    z_dist = dict(zip(distritos, rng.normal(0, cfg.sigma_distrito, len(distritos))))
    z_eq_campo = {c: z_eq + rng.normal(0, cfg.ruido_campo, n_eq) for c in BASE_LOGIT}
    equipe_salto = int(rng.integers(n_eq)) if cfg.equipe_com_salto else -1

    # ---- esqueleto: equipe x mes x atendimentos --------------------------
    por_celula = rng.integers(8, 26, size=(n_eq, n_mes))
    eq_idx = np.repeat(np.repeat(np.arange(n_eq), n_mes), por_celula.ravel())
    mes_idx = np.repeat(np.tile(np.arange(n_mes), n_eq), por_celula.ravel())
    n = len(eq_idx)
    distrito = eq["distrito_sanitario_codigo"].to_numpy()[eq_idx]
    z_d = np.array([z_dist[d] for d in distrito])

    dia = rng.integers(1, 29, n)
    hora = rng.integers(7, 17, n)
    minuto = rng.integers(0, 60, n)
    datas = pd.to_datetime([f"{meses[m]}-{d:02d}" for m, d in zip(mes_idx, dia)])

    faixa = rng.choice(len(FAIXAS_IDADE), size=n, p=PESO_IDADE)
    lo = np.array([f[0] for f in FAIXAS_IDADE])[faixa]
    hi = np.array([f[1] for f in FAIXAS_IDADE])[faixa]
    idade = lo + np.floor(rng.random(n) * (hi - lo + 1)).astype(int)

    prof_idx = rng.choice(3, size=n, p=PESO_PROFISSIONAL)
    efeito_prof = np.array([cfg.efeito_acs, EFEITO_PROFISSIONAL_FIXO[1], EFEITO_PROFISSIONAL_FIXO[2]])[prof_idx]
    tipo_atend = rng.choice(["Primeira consulta", "Retorno"], size=n, p=[0.35, 0.65])

    # ---- quem pergunta cada campo ---------------------------------------
    def perguntou(campo: str) -> np.ndarray:
        eta = (BASE_LOGIT[campo] + z_eq_campo[campo][eq_idx] + z_d
               + efeito_prof + TENDENCIA_POR_MES * mes_idx)
        if campo in ("orientacao", "genero") and equipe_salto >= 0:
            eta = eta + np.where(eq_idx == equipe_salto, np.where(mes_idx >= MES_DO_SALTO, 3.0, -2.0), 0.0)
        return rng.random(n) < _sigmoid(eta)

    pergunta = {c: perguntou(c) for c in BASE_LOGIT}
    adulto_lgbt = idade >= P.IDADE_MINIMA_LGBT          # regra da Secretaria / Etapa 04
    pergunta["orientacao"] &= adulto_lgbt
    pergunta["genero"] &= adulto_lgbt

    # ---- raca/cor --------------------------------------------------------
    raca = rng.choice(list(P.PROBS_RACA), size=n, p=list(P.PROBS_RACA.values())).astype(object)
    if cfg.raca_territorial:
        # fluxo aleatorio PROPRIO: o sorteio acima continua consumindo o mesmo fluxo do cenario base, entao todo o resto fica identico
        rng_raca = np.random.default_rng([seed, 17])
        for d in np.unique(distrito):
            m = distrito == d
            probs = racas_por_distrito[d]
            raca[m] = rng_raca.choice(list(probs), size=int(m.sum()), p=list(probs.values()))
    if cfg.anomalia_raca_distrito:
        anomalo = (distrito == cfg.anomalia_raca_distrito) & (rng.random(n) < cfg.pct_amarela_anomalia)
        raca[anomalo] = "Amarela"                         # reinjetada APOS o sorteio
    raca = pd.Series(np.where(pergunta["raca_cor"], raca, None), dtype=object)

    # ---- deficiencia (base do Censo: 2 anos ou mais) ---------------------
    # taxa da faixa etaria (3% ate os 14 anos, ~54% a partir dos 90): o mesmo fluxo aleatorio de antes, so muda o limiar
    tem = (rng.random(n) < P.taxa_deficiencia_da_idade(idade)) & (idade >= P.IDADE_MINIMA_CENSO_DEFICIENCIA)
    tipo_def = rng.choice(list(P.PROBS_DEFICIENCIA_TIPO), size=n, p=list(P.PROBS_DEFICIENCIA_TIPO.values()))
    asked_def = pergunta["deficiencia"]
    tem_def = pd.array(np.where(asked_def, tem, None), dtype="boolean")
    def_censo = pd.Series(np.where(asked_def & tem, tipo_def, None), dtype=object)
    def_ficha = def_censo.map(P.TIPO_CENSO_PARA_FICHA)

    # ---- genero e orientacao (aula 9; H8: independentes) -----------------
    genero, orientacao = P.sortear_genero_orientacao(rng, n)
    informa_g = rng.random(n) < P.P_SIM
    informa_o = rng.random(n) < P.P_SIM
    deseja_g = pd.array(np.where(pergunta["genero"], informa_g, None), dtype="boolean")
    deseja_o = pd.array(np.where(pergunta["orientacao"], informa_o, None), dtype="boolean")
    ident = pd.Series(np.where(pergunta["genero"] & informa_g, genero, None), dtype=object)
    orient = pd.Series(np.where(pergunta["orientacao"] & informa_o, orientacao, None), dtype=object)
    nome_social = pd.Series(np.where(ident.isin(P.GENEROS_COM_NOME_SOCIAL), "Preenchido", None), dtype=object)

    # ---- microareas (3 a 5 por equipe) -----------------------------------
    n_micro = rng.integers(3, 6, n_eq)
    microareas = pd.DataFrame({
        "codigo_equipe": np.repeat(eq["codigo_equipe"].to_numpy(), n_micro),
        "codigo": [f"{i:02d}" for k in n_micro for i in range(1, k + 1)],
    })
    micro_pessoa = [f"{int(rng.integers(1, n_micro[e] + 1)):02d}" for e in eq_idx]

    atend = pd.DataFrame({
        "id_atendimento": np.arange(1, n + 1),
        "codigo_equipe": eq["codigo_equipe"].to_numpy()[eq_idx],
        "cnes_unidade": eq["cnes_unidade"].to_numpy()[eq_idx],
        "distrito_sanitario_codigo": distrito,
        "data_hora_atendimento": datas + pd.to_timedelta(hora, unit="h") + pd.to_timedelta(minuto, unit="m"),
        "tipo_atendimento": tipo_atend,
        "profissional_tipo": np.array(PROFISSIONAIS)[prof_idx],
        "turno_atendimento": np.where(hora < 12, "Manhã", "Tarde"),
        "idade": idade,
        "raca_cor": raca,
        "tem_deficiencia": tem_def,
        "deficiencia_censo": def_censo,
        "deficiencia_ficha": def_ficha,
        "deseja_informar_orientacao_sexual": deseja_o,
        "orientacao_sexual": orient,
        "deseja_informar_identidade_genero": deseja_g,
        "identidade_genero": ident,
        "nome_social": nome_social,
        "codigo_microarea": micro_pessoa,
        "_rnd_nascimento": rng.integers(0, 360, n),   # < 360: a idade em anos exatos nunca muda
    })
    return ResultadoMock(atend, microareas, cfg, seed)


def calcular_nascimento(atend: pd.DataFrame) -> pd.Series:
    """Data de nascimento coerente com a idade em ANOS EXATOS do calendario na data do atendimento."""
    data = atend["data_hora_atendimento"].dt.normalize()
    nasc = pd.Series(pd.NaT, index=atend.index, dtype="datetime64[ns]")
    for k in atend["idade"].unique():
        m = atend["idade"] == k
        nasc[m] = data[m] - pd.DateOffset(years=int(k)) - pd.to_timedelta(atend.loc[m, "_rnd_nascimento"], unit="D")
    return nasc
