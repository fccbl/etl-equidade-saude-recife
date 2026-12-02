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


def estilo() -> None:
    st.html(CSS)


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


def seletor_periodo(fonte: str) -> None:
    """Filtro de periodo (datas exatas) na barra lateral, valido para todas as telas de atendimentos.

    Os limites saem dos dados da fonte. A escolha fica em st.session_state["periodo"] e na URL; ao trocar de fonte, uma escolha que
    nao cabe nos limites novos volta para "todo o periodo". Fonte sem atendimentos (ex.: a publica) nao mostra o filtro.
    """
    limites = dados.intervalo_datas(fonte)
    if not limites:
        st.session_state.pop("_periodo_limites", None)
        return
    ini, fim = limites
    st.session_state["_periodo_limites"] = (ini, fim)
    atual = st.session_state.get("periodo")
    escolha_valida = isinstance(atual, (tuple, list)) and (len(atual) < 2 or (ini <= atual[0] <= atual[1] <= fim))
    if not escolha_valida:
        st.session_state["periodo"] = (ini, fim)

    def _definir(de, ate):
        st.session_state["periodo"] = (de, ate)

    st.date_input("Período dos atendimentos", min_value=ini, max_value=fim, key="periodo", format="DD/MM/YYYY", bind="query-params",
                  help=f"Vale para todas as telas. A fonte tem atendimentos de {ini:%d/%m/%Y} a {fim:%d/%m/%Y}. "
                       "Escolha a data inicial e a final (inclusive).")
    c1, c2, c3 = st.columns(3, gap="small")
    c1.button("Tudo", on_click=_definir, args=(ini, fim), key="periodo_tudo", width="stretch", help="Todo o período da fonte.")
    c2.button("90 d", on_click=_definir, args=(max(ini, fim - timedelta(days=89)), fim), key="periodo_90", width="stretch",
              help="Últimos 90 dias com atendimento (contados a partir da data mais recente da fonte).")
    c3.button("30 d", on_click=_definir, args=(max(ini, fim - timedelta(days=29)), fim), key="periodo_30", width="stretch",
              help="Últimos 30 dias com atendimento (contados a partir da data mais recente da fonte).")


def periodo() -> tuple[str | None, str | None]:
    """(inicio, fim) em texto ISO para as consultas de dados.py; (None, None) quando vale o periodo inteiro ou ha so uma das datas."""
    limites = st.session_state.get("_periodo_limites")
    escolha = st.session_state.get("periodo")
    if not limites or not isinstance(escolha, (tuple, list)) or len(escolha) != 2:
        return None, None
    ini, fim = escolha
    if ini <= limites[0] and fim >= limites[1]:
        return None, None                                       # periodo inteiro: usa as views como sempre
    return ini.isoformat(), fim.isoformat()


def texto_periodo() -> str | None:
    """Frase curta com o periodo em vigor, para o selo e para legendas. None se a fonte nao tem atendimentos."""
    limites = st.session_state.get("_periodo_limites")
    if not limites:
        return None
    ini, fim = periodo()
    if ini is None:
        return f"período: todo o histórico ({limites[0]:%d/%m/%Y} a {limites[1]:%d/%m/%Y})"
    de, ate = date.fromisoformat(ini), date.fromisoformat(fim)
    return f"período: {de:%d/%m/%Y} a {ate:%d/%m/%Y}"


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
    if texto_periodo():
        partes.append(texto_periodo())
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


def exigir_periodo(fonte: str) -> dict:
    """Como exigir_atendimentos, e ainda para a pagina se o periodo escolhido nao tem nenhum atendimento. Devolve o resumo do periodo."""
    exigir_atendimentos(fonte)
    r = dados.resumo(fonte, *periodo())
    if r["atendimentos"] == 0:
        st.info("Não há atendimentos no período escolhido. Amplie as datas na barra lateral ou use o atalho **Tudo**.",
                icon=":material/event_busy:", title="Sem atendimentos no período")
        st.stop()
    return r


def cabecalho_kpi(rotulo: str, pct: float | None, k: int, n: int, ok: bool) -> None:
    valor = "—" if (pct is None or not ok) else f"{pct:.1f}".replace(".", ",") + "%"
    ajuda = f"{formatar_int(k)} de {formatar_int(n)} atendimentos" + ("" if ok else " (n insuficiente)")
    st.metric(rotulo, valor, help=ajuda, border=True)
