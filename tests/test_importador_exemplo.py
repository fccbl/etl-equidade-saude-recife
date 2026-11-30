"""O exemplo de importacao tem de PASSAR no validador e acompanhar o contrato (sem banco)."""
from datetime import datetime
from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook

from src.importer import contrato as C
from src.importer import exemplo as E
from src.importer import validador as V
from tests.test_importador_validador import DOM

HOJE = datetime(2026, 11, 23)
EQUIPES = ["0001", "0002", "0003"]
DOM_EX = V.Dominios(**{**DOM.__dict__, "equipes": set(EQUIPES)})


def _validar(conteudo: bytes):
    df, problemas_leitura = V.ler_csv(conteudo)
    assert df is not None and not problemas_leitura, [p.como_dict() for p in problemas_leitura]
    relatorio, _ = V.validar(df, DOM_EX, HOJE)
    return relatorio


def test_csv_de_exemplo_passa_no_validador_sem_erros_nem_avisos():
    rel = _validar(E.modelo_csv(EQUIPES))
    assert rel.ok, [p.como_dict() for p in rel.erros]
    assert rel.total_linhas == 6 and not rel.avisos


def test_exemplo_cobre_os_casos_do_dia_a_dia():
    d = E.linhas_exemplo(EQUIPES)
    assert (d["raca_cor"] == "").any()                                   # nada coletado
    assert (d["deseja_informar_orientacao_sexual"] == "Não").any()       # recusa e resposta valida
    assert d["id_externo_pessoa"].duplicated().any()                     # pessoa com mais de um atendimento
    assert (d["nome_social"] == "Preenchido").any()
    assert d["deficiencia"].str.contains(";").any()                      # mais de uma deficiencia


def test_excel_de_exemplo_tem_tres_abas_e_a_aba_modelo_valida():
    wb = load_workbook(BytesIO(E.modelo_xlsx(EQUIPES)))
    assert wb.sheetnames == ["Modelo", "Como preencher", "Valores aceitos"]
    linhas = [["" if v is None else str(v) for v in linha] for linha in wb["Modelo"].values]
    assert linhas[0] == E.ORDEM and len(linhas) == 7
    csv = "\n".join(",".join(f'"{v}"' for v in linha) for linha in linhas).encode("utf-8")
    rel = _validar(csv)
    assert rel.ok, [p.como_dict() for p in rel.erros]
    assert wb["Modelo"]["I2"].number_format == "@"                       # microarea 01 nao vira 1


def test_guia_e_cabecalho_acompanham_o_contrato():
    assert set(E.ORDEM) == set(C.COLUNAS) and len(E.ORDEM) == len(C.COLUNAS)
    assert {c for c, obrigatoria, *_ in E.GUIA if obrigatoria} == set(C.OBRIGATORIAS)
    assert [c for c, *_ in E.GUIA] == E.ORDEM
    modelo = Path(__file__).resolve().parents[1] / "docs" / "banco-de-dados" / "modelo_importacao_pec.csv"
    assert modelo.read_text(encoding="utf-8").strip().split(",") == E.ORDEM


def test_sem_equipes_no_cadastro_o_exemplo_usa_um_marcador():
    assert set(E.linhas_exemplo([])["codigo_equipe"]) == {"INE_DA_EQUIPE"}
