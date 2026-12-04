"""Cenarios do mock. Cada cenario so altera o COMPORTAMENTO DE PREENCHIMENTO e anomalias
de demonstracao; as proporcoes de conteudo (raca, genero, orientacao...) vem sempre de params/."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Cenario:
    nome: str
    descricao: str
    efeito_acs: float = -0.9          # efeito (em logit) de ser atendimento de ACS sobre a chance de perguntar (hipotese H10)
    sigma_equipe: float = 0.8         # desigualdade entre equipes (efeito latente)
    sigma_distrito: float = 0.3       # desigualdade entre distritos (efeito latente)
    ruido_campo: float = 0.4          # variacao persistente da equipe em cada campo (alem do efeito comum)
    anomalia_raca_distrito: str | None = None   # distrito com registro anomalo de "Amarela"
    pct_amarela_anomalia: float = 0.40
    equipe_com_salto: bool = False    # uma equipe com alta atipica de preenchimento a partir do mes 6
    raca_territorial: bool = False    # raca/cor sorteada com a proporcao REAL de cada distrito (Censo 2022 por bairro)


CENARIOS: dict[str, Cenario] = {
    "base": Cenario("base", "Proporcoes do Censo/PNS; preenchimento desigual entre equipes, menor para ACS."),
    "anomalia_d03": Cenario("anomalia_d03", "Base + registro anomalo de 'Amarela' no Distrito 03 (inconsistencia de cadastro).",
                            anomalia_raca_distrito="03"),
    "equipe_com_salto": Cenario("equipe_com_salto", "Base + uma equipe com salto atipico de preenchimento nos ultimos meses.",
                                equipe_com_salto=True),
    "baixa_adesao_acs": Cenario("baixa_adesao_acs", "Base com preenchimento ainda menor nos atendimentos de ACS.",
                                efeito_acs=-1.8),
    "sem_efeito_equipe": Cenario("sem_efeito_equipe", "CONTROLE NEGATIVO: sem desigualdade persistente entre equipes nem distritos. "
                                 "Um classificador nao deveria prever bem aqui.", sigma_equipe=0.0, sigma_distrito=0.0, ruido_campo=0.0),
    "base_territorial": Cenario("base_territorial", "Base, mas a raca/cor de cada distrito segue o Censo 2022 por bairro (em vez da "
                                "proporcao do Recife inteiro). So a raca/cor muda em relacao ao base.", raca_territorial=True),
    "completo": Cenario("completo", "Todas as anomalias de demonstracao juntas.",
                        efeito_acs=-1.4, anomalia_raca_distrito="03", equipe_com_salto=True),
}
