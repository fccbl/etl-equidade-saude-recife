"""Assistente de perguntas SEM IA generativa.

Reconhece a pergunta por palavras-chave e roda uma consulta PRONTA, de leitura, sobre as views agregadas do banco.
Nao escreve SQL a partir do texto digitado (nada do que a pessoa digita chega ao banco), nao envia dado para servico
externo e nao devolve linha individual: so agregados por distrito, equipe ou mes. Roda em qualquer hospedagem, sem chave.
"""
import re
import unicodedata
from dataclasses import dataclass
from typing import Callable

import pandas as pd

from src.app.estatistica import N_MINIMO, formatar_int, formatar_pct
from src.app.mapas import LIMITE_MODERADA

PARADAS = {"que", "qual", "quais", "como", "para", "com", "por", "uma", "uns", "dos", "das", "nos", "nas", "mais", "tem", "sao",
           "esta", "estao", "ser", "foi", "ha", "existe", "existem", "pode", "meu", "nosso", "sobre", "onde", "quem", "quanto",
           "quantos", "quantas", "dos", "das", "num", "numa", "pelo", "pela", "isso", "esse", "essa", "esses", "essas", "voce"}


def tokens(texto: str) -> set[str]:
    """Palavras sem acento, minusculas e no singular simples ('equipes' -> 'equipe'). Sem palavras de ligacao."""
    sem = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    palavras = [p for p in re.findall(r"[a-z0-9]+", sem) if len(p) > 2 and p not in PARADAS]
    return {p[:-1] if len(p) > 3 and p.endswith("s") else p for p in palavras}


@dataclass
class Resposta:
    texto: str
    tabela: pd.DataFrame
    grafico: tuple[str, str, str, str] | None = None        # (tipo 'barra'|'linha', coluna x, coluna y, rotulo de y)
    vazia: bool = False


@dataclass(frozen=True)
class Pergunta:
    id: str
    titulo: str
    palavras: str                       # palavras-chave (passam pelo mesmo `tokens`)
    consulta: str                       # de onde vem o dado (mostrado para quem quiser conferir)
    executar: Callable
    exige_atendimentos: bool = True

    @property
    def chaves(self) -> set[str]:
        return tokens(self.palavras)


def _pct(k, n) -> float | None:
    return None if not n else round(100.0 * float(k) / float(n), 1)


def _vazio(texto: str) -> Resposta:
    return Resposta(texto, pd.DataFrame(), vazia=True)


# ------------------------------------------------------------------ respostas
def _equipes_menor(d, fonte) -> Resposta:
    eq = d.equipes(fonte)
    eq = eq[eq["total_atendimentos"] >= N_MINIMO].nsmallest(10, "completude_raca_cor_pct")
    if eq.empty:
        return _vazio("Nenhuma equipe atingiu o mínimo de atendimentos para entrar na comparação.")
    t = eq[["nome_equipe", "unidade", "distrito", "total_atendimentos", "completude_raca_cor_pct"]].rename(columns={
        "nome_equipe": "Equipe", "unidade": "Unidade", "distrito": "Distrito", "total_atendimentos": "Atendimentos",
        "completude_raca_cor_pct": "Raça/cor (%)"})
    primeira = t.iloc[0]
    return Resposta(f"As {len(t)} equipes com menor preenchimento de raça/cor (mínimo de {N_MINIMO} atendimentos). "
                    f"A menor é **{primeira['Equipe']}** ({primeira['Unidade']}, distrito {primeira['Distrito']}), "
                    f"com {formatar_pct(primeira['Raça/cor (%)'])}.",
                    t, ("barra", "Equipe", "Raça/cor (%)", "Raça/cor registrada (%)"))


def _lista_de_distritos(t: pd.DataFrame, com_taxa: bool = True) -> str:
    itens = [f"distrito {r['Distrito']}" + (f" ({formatar_pct(r['Raça/cor (%)'])})" if com_taxa else "") for _, r in t.iterrows()]
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def _distritos_ranking(d, fonte) -> Resposta:
    """Quais distritos precisam de atencao e quais estao dentro do esperado no preenchimento de raca/cor.

    Linguagem neutra, sem "melhor"/"pior": o painel informa, nao julga (pedido do Rodrigo, 07/12/2026). O corte e o das
    faixas do painel (LIMITE_MODERADA, o mesmo de fn_classificar_completude), nao uma meta oficial; distrito com menos de
    N_MINIMO atendimentos fica sem conclusao.
    """
    de = d.equidade_distrital(fonte).sort_values("completude_raca_cor_pct")
    t = de[["distrito_sanitario_codigo", "total_atendimentos", "completude_raca_cor_pct"]].rename(columns={
        "distrito_sanitario_codigo": "Distrito", "total_atendimentos": "Atendimentos", "completude_raca_cor_pct": "Raça/cor (%)"})
    poucos = t["Atendimentos"] < N_MINIMO
    atencao = ~poucos & (t["Raça/cor (%)"] < LIMITE_MODERADA)
    esperado = ~poucos & (t["Raça/cor (%)"] >= LIMITE_MODERADA)
    t = t.assign(Situação=["n insuficiente" if p else "precisa de atenção" if a else "dentro do esperado"
                           for p, a in zip(poucos, atencao)])
    corte = f"{LIMITE_MODERADA:.0f}%"
    partes = [f"**Precisam de atenção** (abaixo de {corte}): {_lista_de_distritos(t[atencao])}." if atencao.any()
              else f"Nenhum distrito abaixo de {corte}.",
              f"**Dentro do esperado** ({corte} ou mais, faixa Alta): {_lista_de_distritos(t[esperado])}." if esperado.any()
              else f"Nenhum distrito está na faixa Alta ({corte} ou mais)."]
    if poucos.any():
        partes.append(f"Com menos de {N_MINIMO} atendimentos, sem conclusão: {_lista_de_distritos(t[poucos], com_taxa=False)}.")
    partes.append(f"O corte de {corte} é o das faixas do painel, não uma meta oficial.")
    return Resposta(" ".join(partes), t, ("barra", "Distrito", "Raça/cor (%)", "Raça/cor registrada (%)"))


def _pretos_pardos(d, fonte) -> Resposta:
    de = d.equidade_distrital(fonte)
    t = de[["distrito_sanitario_codigo", "percentual_preto_ou_pardo_observado", "percentual_preto_ou_pardo_referencia",
            "diferenca_referencia_observado_pontos_percentuais"]].rename(columns={
        "distrito_sanitario_codigo": "Distrito", "percentual_preto_ou_pardo_observado": "Observado (%)",
        "percentual_preto_ou_pardo_referencia": "Referência (%)", "diferenca_referencia_observado_pontos_percentuais": "Diferença (p.p.)"})
    if t["Diferença (p.p.)"].dropna().empty:
        return _vazio("Sem dados suficientes para comparar com a referência do Censo.")
    maior = t.loc[t["Diferença (p.p.)"].abs().idxmax()]
    aviso = " A referência de alguns distritos é simulada." if de["referencia_simulada"].any() else ""
    return Resposta(f"Maior diferença entre o observado e a referência do Censo: **distrito {maior['Distrito']}** "
                    f"({maior['Diferença (p.p.)']:+.1f} pontos percentuais).{aviso}", t,
                    ("barra", "Distrito", "Diferença (p.p.)", "Diferença para a referência (p.p.)"))


def _risco(d, fonte) -> Resposta:
    ex = d.ml_execucao(fonte)
    if ex is None:
        return _vazio("Ainda não há modelo de risco treinado para esta fonte.")
    p = d.ml_predicoes(fonte, int(ex["id_execucao"]))
    alto = p[p["risco_alto"]].head(10)
    t = alto[["posicao", "nome_equipe", "unidade", "distrito", "probabilidade"]].assign(
        probabilidade=lambda x: (100 * x["probabilidade"]).round(0)).rename(columns={
        "posicao": "Posição", "nome_equipe": "Equipe", "unidade": "Unidade", "distrito": "Distrito", "probabilidade": "Prob. (%)"})
    aviso = " (modelo treinado em dados estatísticos (sintéticos): demonstra a técnica, não é um achado)" if ex.get("sintetico") else ""
    return Resposta(f"{formatar_int(int(p['risco_alto'].sum()))} de {formatar_int(len(p))} equipes estão em risco alto de baixo "
                    f"preenchimento em {ex['mes_previsto']}. As 10 primeiras:{aviso}", t, ("barra", "Equipe", "Prob. (%)", "Probabilidade (%)"))


def _evolucao(d, fonte) -> Resposta:
    ev = d.evolucao_mensal(fonte, None)
    if ev.empty:
        return _vazio("Não há atendimentos para mostrar a evolução.")
    t = pd.DataFrame({"Mês": ev["mes"], "Atendimentos": ev["atendimentos"],
                      "Raça/cor (%)": [_pct(k, n) for k, n in zip(ev["perguntou_raca"], ev["atendimentos"])],
                      "Orientação 10+ (%)": [_pct(k, n) for k, n in zip(ev["perguntou_orientacao"], ev["atendimentos_10_mais"])]})
    a, b = t.iloc[0], t.iloc[-1]
    return Resposta(f"De {a['Mês']} a {b['Mês']}, o registro de raça/cor foi de {formatar_pct(a['Raça/cor (%)'])} para "
                    f"{formatar_pct(b['Raça/cor (%)'])}. Por mês o número é pequeno: leia a tendência, não cada ponto.",
                    t, ("linha", "Mês", "Raça/cor (%)", "Raça/cor registrada (%)"))


def _deficiencia(d, fonte) -> Resposta:
    pd_ = d.por_distrito(fonte)
    t = pd.DataFrame({"Distrito": pd_["distrito"], "Com deficiência": pd_["com_deficiencia"], "Base (2+ anos)": pd_["deficiencia_base"],
                      "Proporção (%)": [_pct(k, n) for k, n in zip(pd_["com_deficiencia"], pd_["deficiencia_base"])]})
    if t["Proporção (%)"].dropna().empty:
        return _vazio("Não há pessoas perguntadas sobre deficiência para calcular a proporção.")
    maior = t.loc[t["Proporção (%)"].idxmax()]
    return Resposta(f"Maior proporção de pessoas com deficiência entre as perguntadas: **distrito {maior['Distrito']}** "
                    f"({formatar_pct(maior['Proporção (%)'])}). Referência do Censo 2022 no município: 8,4%.",
                    t, ("barra", "Distrito", "Proporção (%)", "Pessoas com deficiência (%)"))


def _orientacao_genero(d, fonte) -> Resposta:
    r = d.resumo(fonte)
    linhas = [("Raça/cor", r["perguntou_raca"], r["atendimentos"]), ("Deficiência", r["perguntou_deficiencia"], r["atendimentos"]),
              ("Orientação sexual (10+)", r["perguntou_orientacao"], r["atendimentos_10_mais"]),
              ("Identidade de gênero (10+)", r["perguntou_genero"], r["atendimentos_10_mais"])]
    t = pd.DataFrame([{"Campo": c, "Perguntados": k, "Base": n, "Taxa de pergunta (%)": _pct(k, n)} for c, k, n in linhas])
    return Resposta(f"Em {formatar_pct(t.iloc[2]['Taxa de pergunta (%)'])} dos atendimentos de pessoas com 10+ anos perguntou-se a "
                    f"orientação sexual, e em {formatar_pct(t.iloc[3]['Taxa de pergunta (%)'])} a identidade de gênero. "
                    "'Não quis informar' conta como pergunta feita.", t, ("barra", "Campo", "Taxa de pergunta (%)", "Taxa de pergunta (%)"))


def _atualizacao(d, fonte) -> Resposta:
    a = d.atualizacoes()
    t = a[["descricao", "idade_dias", "limite_dias", "situacao"]].rename(columns={
        "descricao": "Conjunto de dados", "idade_dias": "Idade (dias)", "limite_dias": "Limite (dias)", "situacao": "Situação"})
    ok = int((a["situacao"] == "ok").sum())
    return Resposta(f"{ok} de {len(a)} conjuntos de dados públicos estão dentro do prazo de atualização.", t)


def _territorio(d, fonte) -> Resposta:
    x = d.territorio(fonte)
    t = pd.DataFrame([("Unidades de saúde", x["unidades"]), ("Equipes (todas)", x["equipes"]), ("Equipes ESF ativas", x["esf_ativas"]),
                      ("Distritos sanitários", x["distritos"])], columns=["Indicador", "Quantidade"])
    return Resposta(f"{formatar_int(x['unidades'])} unidades, {formatar_int(x['equipes'])} equipes "
                    f"({formatar_int(x['esf_ativas'])} ESF ativas) e {x['distritos']} distritos sanitários.", t)


PERGUNTAS: list[Pergunta] = [
    Pergunta("equipes_menor", "Quais equipes têm menor preenchimento de raça/cor?",
             "equipe menor pior baixo preenchimento raça cor prioridade capacitar capacitação apoio ranking",
             "vw_completude_por_equipe", _equipes_menor),
    Pergunta("distritos_ranking", "Quais distritos precisam de atenção no preenchimento de raça/cor?",
             "distrito melhor pior atenção esperado preenche preenchimento completude raça cor território", "vw_equidade_distrital", _distritos_ranking),
    Pergunta("pretos_pardos", "Os pretos e pardos estão representados em relação ao Censo?",
             "preto pardo negro negra população referência censo representação observado diferença", "vw_equidade_distrital",
             _pretos_pardos),
    Pergunta("risco", "Quais equipes têm maior risco de baixo preenchimento no próximo mês?",
             "risco previsão prever próximo mês modelo machine learning ml probabilidade futuro", "app.ml_predicao_equipe", _risco),
    Pergunta("evolucao", "Como evoluiu o preenchimento mês a mês?",
             "evolução evoluiu mês tempo tendência histórico melhorou piorou série", "v_atendimentos (por mês)", _evolucao),
    Pergunta("deficiencia", "Qual a proporção de pessoas com deficiência em cada distrito?",
             "deficiência deficiente pcd proporção distrito pessoa com deficiência", "v_atendimentos (por distrito)", _deficiencia),
    Pergunta("orientacao_genero", "Em quantos atendimentos se perguntou orientação sexual e identidade de gênero?",
             "orientação sexual identidade gênero genero lgbt lgbtqiapn perguntou perguntar pergunta", "v_atendimentos", _orientacao_genero),
    Pergunta("atualizacao", "Os dados públicos estão atualizados?",
             "atualizado atualização atualizar defasado desatualizado frescor idade dados públicos cnes ibge", "app.fonte_atualizacao",
             _atualizacao, exige_atendimentos=False),
    Pergunta("territorio", "Quantas unidades, equipes e distritos existem?",
             "quantas unidade equipe distrito território total existe cadastro cnes", "unidade_saude, equipe_saude",
             _territorio, exige_atendimentos=False),
]
POR_ID = {p.id: p for p in PERGUNTAS}


def interpretar(texto: str) -> tuple[Pergunta | None, list[Pergunta]]:
    """(pergunta reconhecida ou None, sugestoes). Reconhece pela maior quantidade de palavras-chave em comum (minimo 1)."""
    chaves = tokens(texto)
    pontos = [(len(chaves & p.chaves), -i, p) for i, p in enumerate(PERGUNTAS)]
    pontos.sort(key=lambda x: (x[0], x[1]), reverse=True)
    if not chaves or pontos[0][0] == 0:
        return None, PERGUNTAS[:5]
    return pontos[0][2], [p for acertos, _, p in pontos[1:] if acertos > 0][:3]


def responder(pergunta: Pergunta, dados, fonte: str) -> Resposta:
    return pergunta.executar(dados, fonte)
