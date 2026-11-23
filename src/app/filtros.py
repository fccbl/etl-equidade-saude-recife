"""Filtros em cascata: cada filtro so oferece as opcoes que existem depois dos filtros anteriores, e o resultado
mostra apenas o que foi escolhido.

Ordem: do mais geral ao mais especifico (ex.: Distrito -> Unidade -> Equipe). Escolher um valor num filtro reduz as
opcoes dos seguintes; se uma escolha antiga deixa de existir, ela e removida sozinha (sem erro).
"""
import pandas as pd
import streamlit as st


def _podar(chave: str, opcoes: list) -> list:
    """Mantem no estado so as escolhas que ainda existem nas opcoes (evita erro quando as opcoes encolhem)."""
    atuais = [v for v in st.session_state.get(chave, []) if v in opcoes]
    if chave in st.session_state and atuais != st.session_state[chave]:
        st.session_state[chave] = atuais
    return atuais


def opcoes_de(tabela: pd.DataFrame, coluna: str) -> list:
    return sorted(tabela[coluna].dropna().unique().tolist())


def cascata(tabela: pd.DataFrame, filtros: list[tuple[str, str]], prefixo: str, placeholder: str = "Todos") -> pd.DataFrame:
    """Desenha os filtros em linha e devolve a tabela ja filtrada.

    filtros: [(rotulo, coluna), ...] do mais geral ao mais especifico. `prefixo` isola o estado de cada pagina.
    """
    restante = tabela
    with st.container(horizontal=True, vertical_alignment="bottom"):
        for rotulo, coluna in filtros:
            chave = f"{prefixo}_{coluna}"
            opcoes = opcoes_de(restante, coluna)
            _podar(chave, opcoes)
            escolhidos = st.multiselect(rotulo, opcoes, key=chave, placeholder=placeholder,
                                        help="Só aparecem as opções que existem com os filtros anteriores.")
            if escolhidos:
                restante = restante[restante[coluna].isin(escolhidos)]
        st.button("Limpar filtros", key=f"{prefixo}_limpar", icon=":material/filter_alt_off:",
                  on_click=limpar, args=(prefixo, [c for _, c in filtros]))
    return restante


def limpar(prefixo: str, colunas: list[str]) -> None:
    for coluna in colunas:
        st.session_state[f"{prefixo}_{coluna}"] = []


def resumo_filtros(tabela_total: int, tabela_filtrada: int, rotulo: str = "registros") -> None:
    if tabela_filtrada != tabela_total:
        st.caption(f"Mostrando {tabela_filtrada} de {tabela_total} {rotulo} (filtros ativos).")
