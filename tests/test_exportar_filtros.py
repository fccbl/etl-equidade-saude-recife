"""Excel exportado e filtros em cascata (sem banco)."""
from io import BytesIO

import pandas as pd
from openpyxl import load_workbook
from streamlit.testing.v1 import AppTest

from src.app import exportar


def _ler(conteudo: bytes):
    return load_workbook(BytesIO(conteudo))


def test_excel_tem_uma_aba_por_tabela_com_os_dados():
    xlsx = exportar.para_excel({"Equipes": pd.DataFrame({"INE": ["a", "b"], "Taxa": [10.5, 20.0]}),
                                "Distritos": pd.DataFrame({"Distrito": ["01"]})})
    wb = _ler(xlsx)
    assert wb.sheetnames == ["Equipes", "Distritos"]
    linhas = list(wb["Equipes"].values)
    assert linhas == [("INE", "Taxa"), ("a", 10.5), ("b", 20.0)]
    assert wb["Equipes"]["A1"].font.bold and wb["Equipes"].freeze_panes == "A2"


def test_nome_de_aba_longo_ou_invalido_ou_repetido_e_corrigido():
    longo = "x" * 50
    xlsx = exportar.para_excel({longo: pd.DataFrame({"a": [1]}), "Raça/cor: [total]": pd.DataFrame({"a": [1]}),
                                longo + "y": pd.DataFrame({"a": [2]})})
    nomes = _ler(xlsx).sheetnames
    assert all(len(n) <= 31 for n in nomes) and len(set(nomes)) == 3
    assert not any(c in n for n in nomes for c in ':\\/?*[]')


def test_data_com_fuso_nao_quebra_o_excel():
    tabela = pd.DataFrame({"quando": pd.to_datetime(["2026-11-23 10:00"]).tz_localize("UTC")})
    assert _ler(exportar.para_excel({"Lotes": tabela}))["Lotes"]["A2"].value.year == 2026


def test_tabela_vazia_gera_so_o_cabecalho():
    wb = _ler(exportar.para_excel({"Vazio": pd.DataFrame({"a": [], "b": []})}))
    assert list(wb["Vazio"].values) == [("a", "b")]


def test_nome_do_arquivo_leva_base_fonte_e_data():
    nome = exportar.nome_arquivo("equipes", "mock")
    assert nome.startswith("equipes_mock_") and nome.endswith(".xlsx")


# ------------------------------------------------------------------ cascata
def _app():
    import pandas as pd
    import streamlit as st

    from src.app import filtros
    tabela = pd.DataFrame({
        "distrito": ["01", "01", "02", "02", "03"],
        "unidade": ["US A", "US B", "US C", "US C", "US D"],
        "equipe": ["EQ1", "EQ2", "EQ3", "EQ4", "EQ5"]})
    sel = filtros.cascata(tabela, [("Distrito", "distrito"), ("Unidade", "unidade"), ("Equipe", "equipe")], "t")
    st.session_state["resultado"] = sel["equipe"].tolist()


def _opcoes(at, rotulo):
    return list(next(w for w in at.multiselect if w.label == rotulo).options)


def test_cascata_sem_escolha_mostra_tudo():
    at = AppTest.from_function(_app).run()
    assert not at.exception
    assert at.session_state["resultado"] == ["EQ1", "EQ2", "EQ3", "EQ4", "EQ5"]
    assert _opcoes(at, "Unidade") == ["US A", "US B", "US C", "US D"]


def test_escolher_o_distrito_reduz_as_opcoes_e_o_resultado():
    at = AppTest.from_function(_app).run()
    at.multiselect(key="t_distrito").set_value(["02"]).run()
    assert not at.exception
    assert _opcoes(at, "Unidade") == ["US C"]
    assert _opcoes(at, "Equipe") == ["EQ3", "EQ4"]
    assert at.session_state["resultado"] == ["EQ3", "EQ4"]


def test_escolha_que_deixa_de_existir_e_removida_sem_erro():
    at = AppTest.from_function(_app).run()
    at.multiselect(key="t_distrito").set_value(["01"]).run()
    at.multiselect(key="t_unidade").set_value(["US A"]).run()
    assert at.session_state["resultado"] == ["EQ1"]
    at.multiselect(key="t_distrito").set_value(["03"]).run()        # US A nao existe mais no distrito 03
    assert not at.exception
    assert at.session_state["t_unidade"] == []
    assert at.session_state["resultado"] == ["EQ5"]


def test_botao_limpar_volta_a_mostrar_tudo():
    at = AppTest.from_function(_app).run()
    at.multiselect(key="t_distrito").set_value(["03"]).run()
    at.button(key="t_limpar").click().run()
    assert not at.exception
    assert len(at.session_state["resultado"]) == 5
