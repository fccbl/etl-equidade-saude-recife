"""Exportacao para Excel (.xlsx): botao de download com uma ou varias abas.

So recebe tabelas que o app ja mostra (agregados por distrito ou equipe); nenhuma linha individual passa por aqui.
"""
from datetime import datetime
from io import BytesIO

import pandas as pd
import streamlit as st
from openpyxl.styles import Font

MIME_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
LIMITE_ABA = 31             # o Excel nao aceita nome de aba maior que 31 caracteres nem com : \ / ? * [ ]


def _nome_aba(nome: str, usados: set[str]) -> str:
    limpo = "".join("-" if c in ':\\/?*[]' else c for c in nome).strip() or "Dados"
    limpo = limpo[:LIMITE_ABA]
    base, n = limpo, 2
    while limpo in usados:                               # nomes de aba nao podem se repetir
        sufixo = f" ({n})"
        limpo = base[:LIMITE_ABA - len(sufixo)] + sufixo
        n += 1
    usados.add(limpo)
    return limpo


def para_excel(abas: dict[str, pd.DataFrame]) -> bytes:
    """Gera o .xlsx em memoria: uma aba por tabela, cabecalho em negrito, colunas ajustadas e primeira linha fixa."""
    saida = BytesIO()
    usados: set[str] = set()
    with pd.ExcelWriter(saida, engine="openpyxl") as escritor:
        for nome, tabela in abas.items():
            aba = _nome_aba(nome, usados)
            tabela = tabela.copy()
            for coluna in tabela.select_dtypes(include=["datetimetz"]).columns:      # Excel nao guarda fuso horario
                tabela[coluna] = tabela[coluna].dt.tz_localize(None)
            tabela.to_excel(escritor, sheet_name=aba, index=False)
            planilha = escritor.sheets[aba]
            planilha.freeze_panes = "A2"
            for celula in planilha[1]:
                celula.font = Font(bold=True)
            for i, coluna in enumerate(tabela.columns, start=1):
                largura = max([len(str(coluna))] + [len(str(v)) for v in tabela[coluna].head(200).tolist()])
                planilha.column_dimensions[planilha.cell(row=1, column=i).column_letter].width = min(max(largura + 2, 8), 50)
    return saida.getvalue()


def nome_arquivo(base: str, fonte: str | None = None) -> str:
    partes = [base] + ([fonte] if fonte else []) + [datetime.now().strftime("%Y-%m-%d")]
    return "_".join(partes) + ".xlsx"


def botao_excel(rotulo: str, abas: dict[str, pd.DataFrame] | pd.DataFrame, base: str, fonte: str | None = None,
                chave: str | None = None) -> None:
    """Botao 'Baixar Excel'. `abas` pode ser uma tabela so (vira a aba 'Dados') ou um dict {nome da aba: tabela}."""
    if isinstance(abas, pd.DataFrame):
        abas = {"Dados": abas}
    st.download_button(rotulo, para_excel(abas), nome_arquivo(base, fonte), MIME_XLSX, icon=":material/download:", key=chave)
