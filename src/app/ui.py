"""Elementos de interface compartilhados: selo da fonte, bloqueio quando nao ha atendimentos, definicoes."""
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


def selo_da_fonte(fonte: str) -> None:
    """Aviso permanente no topo: o que e esta fonte e de quando e."""
    meta = dados.metadados(fonte)
    if meta["sintetico"]:
        st.warning("Os atendimentos desta fonte são **simulados**. Imitam proporções do Recife (PNS 2019, Censo 2022), "
                   "não pessoas. Não use estes números como estatística do Recife.", icon=":material/science:",
                   title="Dados SINTÉTICOS")
    partes = [FONTES[fonte].rotulo]
    if meta.get("extraido_em"):
        partes.append(f"atualizada em {meta['extraido_em']:%d/%m/%Y}")
    if meta.get("referencia"):
        partes.append(meta["referencia"])
    if meta.get("cenario"):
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
                    "Escolha *Simulação* ou *PEC* na barra lateral para ver equidade e qualidade do cadastro.",
                    icon=":material/info:", title="Sem atendimentos nesta fonte")
        else:
            st.info("Ainda não há lote de importação ativo. O administrador pode importar o arquivo na página *Importar dados*.",
                    icon=":material/upload_file:", title="Sem atendimentos nesta fonte")
        st.stop()
    return n


def cabecalho_kpi(rotulo: str, pct: float | None, k: int, n: int, ok: bool) -> None:
    valor = "—" if (pct is None or not ok) else f"{pct:.1f}".replace(".", ",") + "%"
    ajuda = f"{formatar_int(k)} de {formatar_int(n)} atendimentos" + ("" if ok else " (n insuficiente)")
    st.metric(rotulo, valor, help=ajuda, border=True)
