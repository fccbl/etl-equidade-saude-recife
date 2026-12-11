"""Elementos de interface compartilhados: selo da fonte, bloqueio quando nao ha atendimentos, definicoes."""
from datetime import date, timedelta

import streamlit as st

from src.app import dados
from src.app.estatistica import formatar_int
from src.core import frescor
from src.core.config import FONTES, fonte_padrao, fontes_habilitadas

DEFINICOES = (
    "**Como ler os números.** *Taxa de pergunta* = parcela dos atendimentos em que o campo foi perguntado "
    "(resposta Sim **ou Não**). \"Não\" é uma resposta válida, não falta de preenchimento. Orientação sexual e "
    "identidade de gênero valem só para pessoas com 10 anos ou mais. Taxas com menos de 30 registros aparecem "
    "como *n insuficiente*. Os intervalos são IC 95% de Wilson."
)


# KPI justo: o treino (ml/kpi_justo.py) grava abaixo/dentro/acima do esperado (intervalo de 95% abaixo de zero, com zero, acima).
# A tela mostra so duas situacoes, em linguagem neutra (sem "melhor"/"pior"); o valor do KPI ajustado continua na tabela.
SITUACAO_DO_KPI = {"abaixo do esperado": "precisa de atenção", "dentro do esperado": "dentro do esperado",
                   "acima do esperado": "dentro do esperado"}

CSS = """
<style>
/* Mesma cara da tela da API: lateral lilas, cartoes brancos com borda fina, numeros grandes em roxo. */
[data-testid="stMetric"] { background:#fff; border:1px solid #E3E0EE !important; border-radius:12px; padding:18px 18px 14px; }
[data-testid="stMetricValue"] { color:#4A1D8F; font-weight:700; }
[data-testid="stMetricLabel"] p { color:#6B6880; font-size:13px; }
[data-testid="stVerticalBlockBorderWrapper"] { background:#fff; border-color:#E3E0EE; }
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNavLink"] { border-radius:8px; font-weight:500; }
[data-testid="stSidebarNavLink"][aria-current="page"] { background:#fff; color:#4A1D8F; }
h1 { font-size:1.6rem !important; }
[data-testid="stSidebarHeader"] { height:auto; padding-top:1.2rem; padding-bottom:.4rem; }
[data-testid="stSidebarLogo"] { height:4.6rem !important; max-width:100%; }
.block-container { max-width:1150px; padding-top:2.2rem; }
</style>
"""


# O calendario do st.date_input usa o idioma do navegador (navigator.language). O painel e em portugues, entao fixamos pt-BR
# antes de qualquer calendario ser desenhado (este script vem no inicio da pagina); nomes de mes e dias da semana saem em portugues.
JS_IDIOMA_PT = """
if (navigator.language !== 'pt-BR') {
  Object.defineProperty(navigator, 'language', {get: () => 'pt-BR', configurable: true});
  Object.defineProperty(navigator, 'languages', {get: () => ['pt-BR', 'pt'], configurable: true});
}
"""


def estilo() -> None:
    st.html(CSS)
    st.html(f"<script>{JS_IDIOMA_PT}</script>", unsafe_allow_javascript=True)


def legenda(mostra: str, como: str, cuidado: str | None = None) -> None:
    """Legenda padrao sob cada grafico: o que esta sendo mostrado, como ler/comparar e (se houver) o cuidado ao interpretar."""
    texto = f":material/info: **O que mostra:** {mostra} **Como ler:** {como}"
    if cuidado:
        texto += f" **Cuidado:** {cuidado}"
    st.caption(texto)


def fonte_atual() -> str:
    """Fonte escolhida na barra lateral. Uma fonte desabilitada (ex.: ?fonte=mock na versao final) cai na padrao."""
    fonte = st.session_state.get("fonte")
    return fonte if fonte in fontes_habilitadas() else fonte_padrao()


def filtro_periodo(fonte: str, pagina: str) -> tuple[str | None, str | None]:
    """Filtro de periodo (datas exatas) da PAGINA: cada tela de atendimentos tem o seu, no ponto onde faz sentido.

    Os limites saem dos dados da fonte. A escolha fica em st.session_state["per_<pagina>"] e na URL; ao trocar de fonte, uma escolha
    que nao cabe nos limites novos volta para "todo o periodo". Devolve (inicio, fim) em texto ISO para as consultas de dados.py,
    ou (None, None) quando vale o periodo inteiro, so uma das datas foi escolhida ou a fonte nao tem atendimentos.
    """
    limites = dados.intervalo_datas(fonte)
    if not limites:
        return None, None
    ini, fim = limites
    chave = f"per_{pagina}"
    atual = st.session_state.get(chave)
    if not (isinstance(atual, (tuple, list)) and (len(atual) < 2 or ini <= atual[0] <= atual[1] <= fim)):
        st.session_state[chave] = (ini, fim)

    def _definir(de, ate):
        st.session_state[chave] = (de, ate)

    with st.container(horizontal=True, vertical_alignment="bottom"):
        st.date_input("Período dos atendimentos", min_value=ini, max_value=fim, key=chave, format="DD/MM/YYYY", bind="query-params", width=290,
                      help=f"Datas inicial e final (inclusive). Esta fonte tem atendimentos de {ini:%d/%m/%Y} a {fim:%d/%m/%Y}.")
        st.button("Tudo", on_click=_definir, args=(ini, fim), key=f"{chave}_tudo", help="Todo o período da fonte.")
        st.button("Últimos 90 dias", on_click=_definir, args=(max(ini, fim - timedelta(days=89)), fim), key=f"{chave}_90",
                  help="Contados a partir da data mais recente da fonte.")
        st.button("Últimos 30 dias", on_click=_definir, args=(max(ini, fim - timedelta(days=29)), fim), key=f"{chave}_30",
                  help="Contados a partir da data mais recente da fonte.")
    escolha = st.session_state[chave]
    if len(escolha) != 2:
        st.caption(":material/event: Escolha também a data final.")
        return None, None
    de, ate = escolha
    if de <= ini and ate >= fim:
        return None, None                                       # periodo inteiro: usa as views como sempre
    return de.isoformat(), ate.isoformat()


def selo_da_fonte(fonte: str) -> None:
    """Aviso permanente no topo: o que e esta fonte e de quando e."""
    meta = dados.metadados(fonte)
    if meta["sintetico"]:
        st.warning("Dados gerados estatisticamente: imitam proporções do Recife (PNS 2019, Censo 2022), não são pessoas. Não use como estatística do Recife.",
                   icon=":material/science:", title="Dados SINTÉTICOS")
    partes = [FONTES[fonte].rotulo]
    if meta.get("extraido_em"):
        partes.append(f"atualizada em {meta['extraido_em']:%d/%m/%Y}")
    if meta.get("referencia") and st.session_state.get("tecnico"):
        partes.append(meta["referencia"])
    if meta.get("cenario") and st.session_state.get("tecnico"):       # detalhe de gerador so no modo tecnico
        partes.append(f"cenário **{meta['cenario']}**, semente {meta['semente']}")
    st.caption(" · ".join(partes))
    alerta = frescor.resumo_alerta(dados.atualizacoes())
    if alerta:
        st.warning(f"{alerta}. O território (unidades e equipes) e a linha de base podem estar desatualizados em relação ao CNES e ao IBGE.",
                   icon=":material/update:", title="Dados públicos defasados")


def exigir_atendimentos(fonte: str) -> int:
    """Interrompe a pagina quando a fonte nao tem atendimentos (ex.: api, ou pec ainda sem lote ativo)."""
    n = dados.total_atendimentos(fonte)
    if n == 0:
        if fonte == "api":
            st.info("A fonte pública (CNES, IBGE, Dados Recife) traz território e linha de base, **sem atendimentos**. "
                    "Escolha *Dados estatísticos* ou *PEC* na barra lateral para ver equidade e qualidade do cadastro.",
                    icon=":material/info:", title="Sem atendimentos nesta fonte")
        else:
            st.info("Ainda não há lote de importação ativo. O administrador pode importar o arquivo na página *Importar dados*.",
                    icon=":material/upload_file:", title="Sem atendimentos nesta fonte")
        st.stop()
    return n


def exigir_periodo(fonte: str, ini: str | None, fim: str | None) -> dict:
    """Para a pagina se o periodo escolhido nao tem nenhum atendimento (o filtro continua visivel acima). Devolve o resumo do periodo."""
    r = dados.resumo(fonte, ini, fim)
    if r["atendimentos"] == 0:
        st.info("Não há atendimentos no período escolhido. Amplie as datas ou use o atalho **Tudo**.",
                icon=":material/event_busy:", title="Sem atendimentos no período")
        st.stop()
    return r


def cabecalho_kpi(rotulo: str, pct: float | None, k: int, n: int, ok: bool) -> None:
    valor = "—" if (pct is None or not ok) else f"{pct:.1f}".replace(".", ",") + "%"
    ajuda = f"{formatar_int(k)} de {formatar_int(n)} atendimentos" + ("" if ok else " (n insuficiente)")
    st.metric(rotulo, valor, help=ajuda, border=True)
