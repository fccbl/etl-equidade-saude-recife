"""Relatorio SBC: referencias cruzadas coerentes e numeros do texto iguais aos dos resultados (nao deixa o texto ficar defasado).
O PDF e gerado em Windows (fontes Times/Arial); aqui so se confere o que esta versionado em docs/relatorio/."""
import json
import re
from pathlib import Path

import pandas as pd
import pytest

from scripts.relatorio_sbc import conteudo as C
from scripts.relatorio_sbc import gerar as G

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "data" / "ml" / "resultados"
TEXTO = " ".join(re.sub(r"</?[bic]>", "", b[1]) for b in C.BLOCOS if b[0] in ("p", "h1", "h2"))


def _num(x: float, casas: int = 3) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def test_referencias_a_figuras_e_tabelas_resolvem():
    figs, tabs = G.numeracao()
    citadas = set(re.findall(r"\{F:(\w+)\}", TEXTO))
    assert citadas and citadas <= set(figs)
    assert set(tabs) == set(G.tabelas())                                   # toda tabela citada tem dados
    for arq in figs:
        assert (RAIZ / "docs" / "relatorio" / "figuras" / f"{arq}.png").exists(), arq
    for n in re.findall(r"Tabela (\d+)", TEXTO):
        assert 1 <= int(n) <= len(tabs)


def test_numeros_do_texto_batem_com_os_resultados():
    hold = pd.read_csv(RES / "holdout.csv")
    modelos = hold[hold["tipo"] != "baseline"]["auc"]
    assert f"entre {_num(modelos.min())} e {_num(modelos.max())} de AUC" in TEXTO
    media_hist = hold.loc[hold["modelo"].str.startswith("Média histórica"), "auc"].iloc[0]
    persist = hold.loc[hold["modelo"].str.startswith("Persistência"), "auc"].iloc[0]
    assert _num(media_hist) in TEXTO and f"({_num(persist)})" in TEXTO
    meta = json.loads((RES / "meta.json").read_text(encoding="utf-8"))
    assert meta["escolhido"].lower() in TEXTO.lower()
    assert f"{100 * meta['prevalencia_treino']:.1f}%".replace(".", ",") in TEXTO and f"{100 * meta['prevalencia_teste']:.1f}%".replace(".", ",") in TEXTO
    cmp_ = meta["comparacao_rankings"]
    assert f"{cmp_['equipes_abaixo_do_esperado']} ficam abaixo e {cmp_['equipes_acima_do_esperado']} acima" in TEXTO
    assert _num(cmp_["spearman_postos"]) in TEXTO
    cal = pd.read_csv(RES / "calibracao.csv")
    assert f"{100 * cal.loc[3, 'previsto']:.1f}%".replace(".", ",") in TEXTO and f"{100 * cal.loc[3, 'observado']:.1f}%".replace(".", ",") in TEXTO


def test_resumo_e_abstract_citam_o_mesmo_intervalo_de_auc():
    assert "0.957 to 0.965" in C.ABSTRACT and "0,957 a 0,965" in C.RESUMO
    assert "0.966" in C.ABSTRACT and "0,966" in C.RESUMO


def test_pdf_versionado_tem_pelo_menos_15_paginas_e_docx_abre():
    pypdf = pytest.importorskip("pypdf")
    docx = pytest.importorskip("docx")
    pdf = RAIZ / "docs" / "relatorio" / "EquiDados_Relatorio_SBC.pdf"
    assert len(pypdf.PdfReader(str(pdf)).pages) >= 15
    d = docx.Document(str(RAIZ / "docs" / "relatorio" / "EquiDados_Relatorio_SBC.docx"))
    assert len(d.tables) == len(G.tabelas()) and len(d.inline_shapes) == len(G.numeracao()[0])
    assert d.sections[0].left_margin.cm == pytest.approx(3.0, abs=0.01) and d.sections[0].top_margin.cm == pytest.approx(3.5, abs=0.01)


def test_referencias_bibliograficas_tem_todas_as_citacoes():
    refs = " ".join(b[1] for b in C.BLOCOS if b[0] == "ref")
    for autor, ano in re.findall(r"\[([A-ZÁÉÍÓÚ][\w\-áéíóúãçêôõ .]+?) (\d{4})\]", TEXTO):
        sobrenome = autor.split(" ")[0]
        assert sobrenome in refs and ano in refs, (autor, ano)
