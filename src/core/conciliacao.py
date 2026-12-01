"""Conciliacao entre os numeros do relatorio do professor e os da fonte publica extraida (IBGE).

Cada linha compara UM numero do relatorio com o que o pipeline obtem dos orgaos, e diz se bate, se a diferenca e
conhecida (e por que), se esta em aberto ou se o metodo e outro. Assim, "de onde vem esse numero?" tem resposta na tela.

Os valores do professor foram copiados de inferencia/validacao/03_testes_validacao.py e das tabelas do relatorio (nao sao importados:
aquele script roda tudo ao ser importado). Os valores da fonte vem do banco (schema api). Poucos valores "externos"
foram conferidos a mao no SIDRA em 20/11/2026 e estao identificados como tais.
"""
from dataclasses import dataclass

import pandas as pd
from sqlalchemy import text

BATE, CONHECIDA, ABERTO, METODO, EXTERNA = "bate", "diferenca_conhecida", "em_aberto", "metodo_diferente", "externa"
ROTULOS = {BATE: "Bate", CONHECIDA: "Diferença conhecida", ABERTO: "Em aberto", METODO: "Método diferente", EXTERNA: "Referência externa"}

# ---- valores do relatorio do professor (inferencia/validacao/03_testes_validacao.py e respostas_sinteticas) ----
PROFESSOR_RACA = {"Branca": 578_413, "Preta": 182_546, "Parda": 722_555, "Amarela": 2_703, "Indígena": 2_656}
PROFESSOR_POPULACAO = 1_488_920                       # n do gerador e linhas de orientacaosexual_sintetica
PROFESSOR_DEFICIENCIA = {"total": 122_531, "base_2_mais": 1_460_199}
PROFESSOR_DEFICIENCIA_TIPOS = {"Enxergar": 71_401, "Ouvir": 20_525, "Andar ou subir degraus": 45_714,
                               "Pegar pequenos objetos": 23_859, "Funções mentais": 23_642}
PROFESSOR_RAZAO_SEXO = 84.9
PROFESSOR_ADULTOS_DISTRITO = {"01": 57_286, "02": 162_217, "03": 106_920, "04": 221_665,
                              "05": 186_746, "06": 198_087, "07": 103_336, "08": 125_440}   # respostas_sinteticas.adultos_18mais_estimados
# ---- conferidos a mao no SIDRA (20/11/2026): nao estao no banco ----
EXTERNAS = {
    "base_2_mais": (1_460_199, "SIDRA 10127, município do Recife"),
    "homens": (683_536, "SIDRA 9514, Censo 2022"), "mulheres": (805_384, "SIDRA 9514, Censo 2022"),
    "adultos_18_exato": (1_169_287, "SIDRA 9514, soma das idades simples de 18 a 100+"),
}
PADRAO_TIPO_DB = {"Enxergar": "enxergar", "Ouvir": "ouvir", "Andar ou subir degraus": "andar",
                  "Pegar pequenos objetos": "pegar", "Funções mentais": "funções mentais"}


@dataclass(frozen=True)
class Linha:
    bloco: str
    indicador: str
    professor: float | str | None
    fonte: float | None
    origem: str
    situacao: str
    nota: str = ""

    @property
    def diferenca(self) -> float | None:
        if isinstance(self.professor, (int, float)) and isinstance(self.fonte, (int, float)):
            return float(self.fonte) - float(self.professor)
        return None


def _l(bloco, indicador, prof, fonte, origem, *, senao=(ABERTO, ""), tol=0.0, fixa=None, nota=""):
    """Se prof == fonte (dentro de `tol`) -> bate; senao usa `senao` (situacao, nota). `fixa` forca a situacao."""
    if fixa:
        return Linha(bloco, indicador, prof, fonte, origem, fixa, nota)
    if isinstance(prof, (int, float)) and isinstance(fonte, (int, float)) and abs(float(fonte) - float(prof)) <= tol:
        return Linha(bloco, indicador, prof, fonte, origem, BATE, nota)
    return Linha(bloco, indicador, prof, fonte, origem, senao[0], senao[1] or nota)


def montar(con) -> list[Linha]:
    """`con`: conexao ao banco com search_path no schema api (ou outro schema com as mesmas tabelas)."""
    raca = {r[0]: int(r[1]) for r in con.execute(text("SELECT raca_cor, populacao FROM censo_raca_cor"))}
    deficiencia = [(r[0], int(r[1]), bool(r[2])) for r in con.execute(text("SELECT tipo_dificuldade, populacao, e_total FROM censo_deficiencia"))]
    dist = pd.read_sql(text("SELECT * FROM v_populacao_distrito ORDER BY 1"), con)
    pop_total = int(con.execute(text("SELECT sum(populacao) FROM populacao_bairro")).scalar())
    linhas: list[Linha] = []

    # ---------------------------------------------------------------- A. total e raca/cor
    A = "Total e raça/cor (Censo 2022, município)"
    linhas.append(_l(A, "População total", PROFESSOR_POPULACAO, pop_total,
                     "IBGE, Censo 2022: soma dos 94 bairros (igual ao total do SIDRA 9605)"))
    for nome, valor in PROFESSOR_RACA.items():
        linhas.append(_l(A, f"Raça/cor: {nome}", valor, raca.get(nome), "SIDRA 9605 (censo_raca_cor)"))
    soma = sum(raca.values())
    linhas.append(_l(A, "Soma das 5 categorias × total oficial", soma, pop_total, "SIDRA 9605: soma das categorias × total",
                     senao=(CONHECIDA, f"Faltam {pop_total - soma} pessoas (0,003%) entre a soma das categorias e o total oficial. "
                                       "O relatório usa a soma nas proporções e o gerador usa o total; o efeito é desprezível.")))
    negra_prof = round(100 * (PROFESSOR_RACA["Preta"] + PROFESSOR_RACA["Parda"]) / sum(PROFESSOR_RACA.values()), 2)
    negra_fonte = round(100 * (raca["Preta"] + raca["Parda"]) / soma, 2)
    linhas.append(_l(A, "Pretos e pardos (% da população)", negra_prof, negra_fonte, "SIDRA 9605", tol=0.005))

    # ---------------------------------------------------------------- B. deficiencia
    B = "Pessoas com deficiência (Censo 2022, 2 anos ou mais)"
    total_def = next(p for t, p, e in deficiencia if e)
    linhas.append(_l(B, "Pessoas com deficiência", PROFESSOR_DEFICIENCIA["total"], total_def, "SIDRA 10127 (censo_deficiencia, linha do total)"))
    base, origem_base = EXTERNAS["base_2_mais"]
    linhas.append(_l(B, "População de 2 anos ou mais", PROFESSOR_DEFICIENCIA["base_2_mais"], base, origem_base + " (conferido a mão em 20/11/2026)"))
    linhas.append(_l(B, "Pessoas com deficiência (% de 2 anos ou mais)", round(100 * PROFESSOR_DEFICIENCIA["total"] / PROFESSOR_DEFICIENCIA["base_2_mais"], 2),
                     round(100 * total_def / base, 2), "calculado: total ÷ base", tol=0.005))
    for tipo, valor in PROFESSOR_DEFICIENCIA_TIPOS.items():
        padrao = PADRAO_TIPO_DB[tipo]
        db = next((p for t, p, e in deficiencia if not e and padrao in t.lower()), None)
        senao = (ABERTO, "O relatório cita 71.401 (SIDRA 10133); a tabela 10127, que o pipeline extrai, dá 71.402. "
                         "PERGUNTA: de onde vem o 71.401? A diferença é de 1 pessoa e não altera nenhum teste.") if tipo == "Enxergar" else (ABERTO, "")
        linhas.append(_l(B, f"Dificuldade permanente: {tipo.lower()}", valor, db, "SIDRA 10127 (censo_deficiencia)", senao=senao))

    # ---------------------------------------------------------------- C. territorio (Censo por bairro -> distrito)
    C = "População por Distrito Sanitário (Censo 2022 por bairro)"
    por_dist = dist.set_index("distrito_sanitario_codigo")
    for cod, valor in PROFESSOR_ADULTOS_DISTRITO.items():
        linhas.append(_l(C, f"Adultos 18+: Distrito {cod}", valor, float(por_dist.loc[cod, "adultos_18_aprox"]),
                         "IBGE, agregados por bairro + mapeamento bairro→distrito do Dados Recife"))
    linhas.append(_l(C, "Adultos 18+: total dos 8 distritos", sum(PROFESSOR_ADULTOS_DISTRITO.values()), float(dist["adultos_18_aprox"].sum()),
                     "idem; adultos 18+ = 20+ mais 40 por cento da faixa 15–19 (as faixas são de 5 anos)"))
    exato, origem_exato = EXTERNAS["adultos_18_exato"]
    falta = exato - sum(PROFESSOR_ADULTOS_DISTRITO.values())
    pct_falta = f"{100 * falta / exato:.2f}".replace(".", ",")
    linhas.append(_l(C, "Adultos 18+ no município: aproximação × valor exato", sum(PROFESSOR_ADULTOS_DISTRITO.values()), exato,
                     origem_exato + " (conferido a mão em 20/11/2026)",
                     senao=(CONHECIDA, f"A aproximação (20+ mais 40% da faixa 15–19) subestima em {falta} adultos ({pct_falta}%). "
                                       "O IBGE não publica 18+ exato por bairro.")))
    h, m = EXTERNAS["homens"][0], EXTERNAS["mulheres"][0]
    linhas.append(_l("Total e raça/cor (Censo 2022, município)", "Razão de sexo (homens por 100 mulheres)", PROFESSOR_RAZAO_SEXO,
                     round(100 * h / m, 2), "SIDRA 9514 (conferido a mão em 20/11/2026): 683.536 homens e 805.384 mulheres", tol=0.05,
                     nota="O arquivo por bairro dá 84,2 e não deve ser usado para este indicador."))

    # ---------------------------------------------------------------- D. referencia racial por distrito (metodo)
    D = "Pretos e pardos por distrito (método)"
    nota_d = ("O relatório aplicou a proporção do Recife inteiro (60,79%) a todos os distritos, porque não havia fonte por distrito. "
              "Agora há (Censo 2022 por bairro) e a proporção varia bastante. Decisão pendente com o professor: manter o método do "
              "relatório ou usar a variação real no mock.")
    for cod in PROFESSOR_ADULTOS_DISTRITO:
        linhas.append(_l(D, f"Pretos e pardos: Distrito {cod}", negra_prof, float(por_dist.loc[cod, "pct_pretos_pardos"]),
                         "IBGE, agregados por bairro (denominador: quem declarou cor ou raça)", fixa=METODO, nota=nota_d))

    # ---------------------------------------------------------------- E. parametros de publicacoes (nao extraidos)
    E = "Parâmetros de publicações (não vêm de API)"
    linhas += [
        _l(E, "Não informa/recusa (PNS 2019)", 3.4, None, "PNS 2019: não sabe 1,1% + recusou 2,3% (publicação)", fixa=EXTERNA),
        _l(E, "LGB no Recife (PNS 2019)", 2.5, None, "PNS 2019, capital (publicação)", fixa=EXTERNA),
        _l(E, "LGB no Brasil (PNS 2019)", 1.8, None, "PNS 2019 (publicação)", fixa=ABERTO,
           nota="PERGUNTA: o slide 5 da aula 9 mostra homo 1,2% + bi 0,7% = 1,9%, e o fator usa 1,8%. Confirmar se 1,8% é a soma exata das "
                "taxas por sexo (1,4+0,5 e 0,9+0,8 ponderadas) ou um arredondamento."),
        _l(E, "Transgênero (Spizzirri et al. 2021)", 0.69, None, "Spizzirri et al., Sci. Reports 2021 (publicação)", fixa=EXTERNA),
        _l(E, "Não-binário (Spizzirri et al. 2021)", 1.19, None, "Spizzirri et al., Sci. Reports 2021 (publicação)", fixa=EXTERNA),
    ]
    return linhas


def para_dataframe(linhas: list[Linha]) -> pd.DataFrame:
    return pd.DataFrame([{"bloco": l.bloco, "indicador": l.indicador, "professor": l.professor, "fonte": l.fonte, "diferenca": l.diferenca,
                          "situacao": l.situacao, "origem": l.origem, "nota": l.nota} for l in linhas])
