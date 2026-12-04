"""Gera o relatorio do EquiDados no formato de artigo SBC (PDF e DOCX) a partir de conteudo.py e dos resultados de ml/data/.

Medidas do template SBC: A4, coluna unica, margens 3,5 cm (topo), 2,5 cm (base) e 3,0 cm (laterais); Times 12 com 6 pt antes de cada
paragrafo; titulo 16 pt negrito centralizado; secoes 13 pt negrito; subsecoes 12 pt negrito; primeira linha de cada paragrafo recuada 1,27 cm
(menos o primeiro da secao); legendas Helvetica (Arial) 10 pt negrito; resumo recuado 0,8 cm; sem cabecalho, rodape ou numero de pagina.

Uso (raiz do projeto):  pip install -r requirements-relatorio.txt ; python -m scripts.relatorio_sbc.gerar
Saidas em docs/relatorio/: EquiDados_Relatorio_SBC.pdf e .docx, e figuras/ (extraidas dos notebooks executados).
"""
import base64
import json
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from scripts.relatorio_sbc import conteudo as C  # noqa: E402

SAIDA = RAIZ / "docs" / "relatorio"
FIGURAS = SAIDA / "figuras"
RES = RAIZ / "ml" / "data" / "resultados"
FONTES = Path("C:/Windows/Fonts")

# figura -> (notebook, posicao da imagem na saida dos graficos)
IMAGENS = {"eda_campos": ("01_eda", 1), "eda_evolucao": ("01_eda", 3), "eda_distrito": ("01_eda", 4), "eda_profissional": ("01_eda", 5),
           "eda_persistencia": ("01_eda", 6), "eda_correlacao": ("01_eda", 7), "mod_validacao": ("02_modelagem", 1),
           "mod_cv_busca": ("02_modelagem", 2), "mod_holdout": ("02_modelagem", 4), "mod_calibracao": ("02_modelagem", 5),
           "mod_kpi": ("02_modelagem", 6), "mod_kpi_simulacao": ("02_modelagem", 8)}


def extrair_figuras() -> None:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    por_nb = {}
    for nome in {v[0] for v in IMAGENS.values()}:
        nb = json.loads((RAIZ / "ml" / "notebooks" / f"{nome}.ipynb").read_text(encoding="utf-8"))
        por_nb[nome] = [o["data"]["image/png"] for c in nb["cells"] if c["cell_type"] == "code" for o in c.get("outputs", [])
                        if "image/png" in o.get("data", {})]
    for arq, (nb, i) in IMAGENS.items():
        (FIGURAS / f"{arq}.png").write_bytes(base64.b64decode(por_nb[nb][i - 1]))


# ------------------------------------------------------------------ tabelas (dados exatos dos CSVs)
def n3(x) -> str:
    return "—" if pd.isna(x) else f"{x:.3f}".replace(".", ",")


def tabelas() -> dict:
    from ml import comparar_modelos as CM
    meta = json.loads((RES / "meta.json").read_text(encoding="utf-8"))
    hold, cv, melhores, cal = (pd.read_csv(RES / n) for n in ("holdout.csv", "cv_padrao.csv", "melhores.csv", "calibracao.csv"))
    validade = pd.read_csv(RES / "kpi_validade.csv")
    kpi = pd.read_csv(RES / "kpi_equipes.csv")
    rec = next(c for c in hold.columns if c.startswith("recall_top"))
    t = {}
    t["t_dados"] = (["Variável", "Tipo", "Descrição"], [
        ["codigo_equipe, distrito", "texto", "Equipe (INE do CNES) e distrito sanitário (01 a 08)"],
        ["data_hora_atendimento", "data/hora", "Quando houve o atendimento (jan a ago/2026)"],
        ["profissional_tipo", "categórica", "ACS, Enfermeiro ou Médico"],
        ["idade", "inteiro", "Idade em anos no atendimento"],
        ["raca_cor, tem_deficiencia", "categórica", "Campos da ficha; vazio = não coletado"],
        ["deseja_informar_orientacao_sexual, deseja_informar_identidade_genero", "lógica",
         "Falso = perguntou e a pessoa preferiu não informar; vazio = não perguntou"],
        ["orientacao_sexual, identidade_genero", "categórica", "Resposta, só quando a pessoa deseja informar (10+ anos)"]], [4.6, 2.2, 6.2])
    t["t_validacao"] = (["Técnica", "Usada?", "Justificativa"], [
        ["Holdout temporal", "Sim", "Dois últimos meses-alvo só para o teste final; nunca vistos na escolha de modelo"],
        ["Validação cruzada temporal (janela expansível)", "Sim, no treino", "Treina até m e valida em m+1; K-Fold aleatório embaralharia meses (vazamento)"],
        ["Leave-one-out", "Não se aplica", "Dependência temporal e por equipe: deixar uma linha de fora mantém as outras da mesma equipe no treino"],
        ["Grid Search", "KNN, árvore, logística", "Espaços pequenos (5 a 20 combinações)"],
        ["Random Search", "RF, AdaBoost, boosting", "Espaços grandes: 10 a 15 combinações sorteadas"],
        ["Métrica de escolha", "AUC", "Classe positiva de cerca de 24%; acurácia seria enganosa"],
        ["Incerteza", "IC 95% por bootstrap", "Sorteia equipes inteiras (linhas da mesma equipe não são independentes)"]], [4.4, 2.8, 5.8])
    linhas = []
    for c in CM.candidatos():
        esp = "; ".join(f"{k.replace('clf__', '').replace('estimator__', 'base_')} ∈ {{{', '.join('nulo' if v is None else str(v) for v in vs)}}}" for k, vs in c.espaco.items())
        linhas.append([c.nome + (" (extra)" if c.familia == "extra" else ""), "grade" if c.busca == "grid" else f"aleatória ({c.n_iter})", esp])
    t["t_modelos"] = (["Modelo", "Busca", "Espaço de hiperparâmetros"], linhas, [3.4, 2.2, 7.4])
    m = melhores.merge(cv[["modelo", "auc_medio", "auc_desvio"]], on="modelo")
    t["t_cv"] = (["Modelo", "AUC padrão", "AUC após a busca", "Desvio", "Melhores hiperparâmetros"],
                 [[r.modelo, n3(r.auc_medio), n3(r.auc_cv), n3(r.auc_cv_desvio), json.loads(r.params).__repr__().replace("'", "").replace("{", "").replace("}", "")]
                  for r in m.sort_values("auc_cv", ascending=False).itertuples()], [3.2, 1.6, 1.9, 1.3, 5.0])
    ordem = hold.sort_values("auc", ascending=False)
    t["t_holdout"] = (["Modelo / baseline", "AUC", "IC 95%", "AUC PR", "Revoc. top 20%", "Brier"],
                      [[("* " if r.tipo == "escolhido" else "") + r.modelo.split(":")[0], n3(r.auc), f"{n3(r.auc_ic_baixo)} a {n3(r.auc_ic_alto)}",
                        n3(r.pr_auc), n3(getattr(r, rec)), n3(r.brier)] for r in ordem.itertuples()], [4.3, 1.3, 2.6, 1.4, 2.0, 1.4])
    t["t_calibracao"] = (["Faixa", "Probabilidade prevista", "Fração observada", "Equipes-mês"],
                         [[str(int(r.faixa)), f"{100 * r.previsto:.1f}%".replace(".", ","), f"{100 * r.observado:.1f}%".replace(".", ","), str(int(r.n))]
                          for r in cal.itertuples()], [2.0, 4.0, 3.6, 3.0])
    cmp_ = meta["comparacao_rankings"]
    t["t_kpi"] = (["Medida", "Valor"], [
        ["Equipes abaixo / dentro / acima do esperado (IC 95%)", f"{(kpi.situacao == 'abaixo do esperado').sum()} / {(kpi.situacao == 'dentro do esperado').sum()} / {(kpi.situacao == 'acima do esperado').sum()}"],
        ["Correlação de postos (índice bruto × ajustado)", n3(cmp_["spearman_postos"])],
        [f"Equipes que saem do top 20% ({cmp_['n_top']}) ao ajustar", str(cmp_["equipes_que_saem_do_top"])],
        ["Efeito de +1 de proporção de ACS no índice", n3(meta["coeficientes_contexto"]["acs"])],
        ["AUC do KPI ajustado (mês seguinte)", n3(validade.loc[0, "auc"])],
        ["AUC da média histórica bruta", n3(validade.loc[1, "auc"])],
        ["AUC do índice bruto do último mês", n3(validade.loc[2, "auc"])]], [9.0, 4.0])
    t["t_mlflow"] = (["Experimento", "Conteúdo", "Runs"], [
        ["equidados-ml-1-validacao-cruzada", "Seis modelos com hiperparâmetros padrão: AUC e PR-AUC por dobra", "6"],
        ["equidados-ml-2-busca-hiperparametros", "Um run pai por modelo e um filho por combinação testada", "6 + 75"],
        ["equidados-ml-3-avaliacao-holdout", "Baselines e modelos: AUC com IC, PR-AUC, Brier, recall e precisão; modelo salvo", "9"],
        ["equidados-ml-4-kpi-justo", "Coeficientes do contexto, rankings, validade preditiva; tabela por equipe", "1"],
        ["equidados-risco-baixo-preenchimento", "Pipeline que alimenta a página Risco do aplicativo", "6"]], [5.4, 6.6, 1.4])
    t["t_espec"] = (["Requisito", "Onde é atendido"], [
        ["Leitura de dados, estatísticas descritivas e tratamento", "Seções 4.1 e 5.1; notebook ml/notebooks/01_eda.ipynb; ml/painel.py"],
        ["Orquestração da ingestão e da preparação dos dados", "Seção 4.2: ingestão validada, agendamento no GitHub Actions, geração e painel"],
        ["Mínimo de 5 visualizações com interpretação", "Seção 5.1 (figuras com interpretação); notebooks 01 e 02"],
        ["Holdout, validação cruzada e Leave-One-Out", "Seção 4.4: holdout e validação cruzada temporais; LOO descartado, com justificativa"],
        ["Random Search e Grid Search", "Seções 4.5 e 5.2; ml/comparar_modelos.py"],
        ["KNN, árvore de decisão, Random Forest, AdaBoost", "Seções 4.5, 5.2 e 5.3, mais regressão logística e gradient boosting"],
        ["MLflow: parâmetros, métricas, experimentos e modelo salvo", "Seções 4.8 e 5.6; cinco experimentos e três modelos registrados"],
        ["Dashboard interativo com métricas e previsões", "Seção 5.7: tela Risco e página Rastreio no MLflow do aplicativo; versão sem banco"],
        ["Métricas do Projeto 3 no dashboard", "Telas Visão geral, Equidade e qualidade, Mapas e Equipes; aba Métricas do Projeto 3"],
        ["Conteinerização com Docker", "Seção 5.8; docker-compose.yml, Dockerfile.ml e Dockerfile.mlflow"],
        ["Relatório SBC com pelo menos 15 páginas", "Este documento"]], [6.2, 7.2])
    return t


# ------------------------------------------------------------------ numeracao automatica de figuras e tabelas
def numeracao() -> tuple[dict, dict]:
    figs, tabs = {}, {}
    for b in C.BLOCOS:
        if b[0] == "fig":
            figs[b[1].replace(".png", "")] = len(figs) + 1
        elif b[0] == "tab":
            tabs[b[1]] = len(tabs) + 1
    return figs, tabs


def expandir(texto: str, figs: dict) -> str:
    return re.sub(r"\{F:(\w+)\}", lambda m: f"Figura {figs[m.group(1)]}", texto)


def sem_marcacao(texto: str) -> str:
    return re.sub(r"</?[bic]>", "", texto)


# ------------------------------------------------------------------ PDF (reportlab)
def gerar_pdf(tabs: dict, figs: dict, tabelas_: dict) -> Path:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    for nome, arq in (("TNR", "times.ttf"), ("TNR-B", "timesbd.ttf"), ("TNR-I", "timesi.ttf"), ("TNR-BI", "timesbi.ttf"),
                      ("ARIAL-B", "arialbd.ttf"), ("ARIAL", "arial.ttf"), ("COUR", "cour.ttf")):
        pdfmetrics.registerFont(TTFont(nome, str(FONTES / arq)))
    pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

    corpo = ParagraphStyle("corpo", fontName="TNR", fontSize=12, leading=14.4, alignment=TA_JUSTIFY, spaceBefore=6, firstLineIndent=1.27 * cm)
    corpo0 = ParagraphStyle("corpo0", parent=corpo, firstLineIndent=0)
    st = {"titulo": ParagraphStyle("titulo", fontName="TNR-B", fontSize=16, leading=19, alignment=TA_CENTER, spaceBefore=12),
          "autores": ParagraphStyle("autores", fontName="TNR-B", fontSize=12, leading=14.4, alignment=TA_CENTER, spaceBefore=12),
          "ender": ParagraphStyle("ender", fontName="TNR", fontSize=12, leading=14.4, alignment=TA_CENTER, spaceBefore=12),
          "email": ParagraphStyle("email", fontName="COUR", fontSize=10, leading=12, alignment=TA_CENTER, spaceBefore=6, spaceAfter=6),
          "resumo": ParagraphStyle("resumo", fontName="TNR", fontSize=12, leading=14.4, alignment=TA_JUSTIFY, leftIndent=0.8 * cm,
                                   rightIndent=0.8 * cm, spaceBefore=12),
          "h1": ParagraphStyle("h1", fontName="TNR-B", fontSize=13, leading=15.6, alignment=TA_LEFT, spaceBefore=12, keepWithNext=1),
          "h2": ParagraphStyle("h2", fontName="TNR-B", fontSize=12, leading=14.4, alignment=TA_LEFT, spaceBefore=12, keepWithNext=1),
          "ref": ParagraphStyle("ref", fontName="TNR", fontSize=12, leading=14.4, alignment=TA_LEFT, spaceBefore=6, leftIndent=0.5 * cm, firstLineIndent=-0.5 * cm),
          "cel": ParagraphStyle("cel", fontName="TNR", fontSize=9.5, leading=11, alignment=TA_LEFT),
          "celb": ParagraphStyle("celb", fontName="TNR-B", fontSize=9.5, leading=11, alignment=TA_LEFT)}
    largura = A4[0] - 6 * cm

    def tags(t: str) -> str:
        t = t.replace("<c>", '<font name="COUR" size="10.5">').replace("</c>", "</font>")
        return t.replace("&", "&amp;").replace("&amp;amp;", "&amp;")

    def legenda(texto: str) -> Paragraph:
        plano = sem_marcacao(texto)
        uma_linha = pdfmetrics.stringWidth(plano, "ARIAL-B", 10) <= largura
        est = ParagraphStyle("leg", fontName="ARIAL-B", fontSize=10, leading=12, spaceBefore=6, spaceAfter=6,
                             alignment=TA_CENTER if uma_linha else TA_JUSTIFY, leftIndent=0 if uma_linha else 0.8 * cm,
                             rightIndent=0 if uma_linha else 0.8 * cm)
        return Paragraph(tags(texto).replace("<i>", "<i>"), est)

    story = [Paragraph(tags(C.TITULO), st["titulo"]), Paragraph(", ".join(C.AUTORES), st["autores"])]
    for linha in C.INSTITUICAO:
        story.append(Paragraph(tags(linha), st["ender"] if linha is C.INSTITUICAO[0] else ParagraphStyle("e2", parent=st["ender"], spaceBefore=0)))
    for e in C.EMAILS:
        story.append(Paragraph(e, st["email"]))
    story.append(Paragraph(f"<b>Abstract.</b> {tags(C.ABSTRACT)}", st["resumo"]))
    story.append(Paragraph(f"<b>Resumo.</b> {tags(C.RESUMO)}", st["resumo"]))

    primeiro = True
    for b in C.BLOCOS:
        tipo = b[0]
        if tipo in ("h1", "h2"):
            story.append(Paragraph(tags(b[1]), st[tipo]))
            primeiro = True
        elif tipo == "p":
            story.append(Paragraph(tags(expandir(b[1], figs)), corpo0 if primeiro else corpo))
            primeiro = False
        elif tipo == "fig":
            from reportlab.lib.utils import ImageReader
            caminho = FIGURAS / b[1]
            w, h = ImageReader(str(caminho)).getSize()
            larg = b[3] * cm
            story.append(KeepTogether([Spacer(1, 6), Image(str(caminho), width=larg, height=larg * h / w, hAlign="CENTER"),
                                       legenda(f"Figura {figs[b[1].replace('.png', '')]}. {b[2]}")]))
        elif tipo == "tab":
            cab, linhas, larguras = tabelas_[b[1]]
            dados = [[Paragraph(tags(c), st["celb"]) for c in cab]] + [[Paragraph(tags(str(c)), st["cel"]) for c in l] for l in linhas]
            tabela = Table(dados, colWidths=[w * cm for w in larguras], hAlign="CENTER", repeatRows=1)
            tabela.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black), ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
                                        ("LINEBELOW", (0, -1), (-1, -1), 0.8, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
            story.append(KeepTogether([legenda(f"Tabela {tabs[b[1]]}. {b[2]}"), tabela, Spacer(1, 6)]))
        elif tipo == "ref":
            story.append(Paragraph(tags(b[1]), st["ref"]))

    SAIDA.mkdir(parents=True, exist_ok=True)
    destino = SAIDA / "EquiDados_Relatorio_SBC.pdf"
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=3 * cm, rightMargin=3 * cm, topMargin=3.5 * cm, bottomMargin=2.5 * cm,
                            title=C.TITULO, author=", ".join(C.AUTORES))
    doc.build(story)
    return destino


# ------------------------------------------------------------------ DOCX (python-docx)
def gerar_docx(tabs: dict, figs: dict, tabelas_: dict) -> Path:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.bottom_margin, sec.left_margin, sec.right_margin = Cm(3.5), Cm(2.5), Cm(3.0), Cm(3.0)
    sec.header_distance = sec.footer_distance = Cm(1.25)

    def fonte(estilo, nome, tam, negrito=False):
        estilo.font.name, estilo.font.size, estilo.font.bold = nome, Pt(tam), negrito
        estilo.element.rPr.rFonts.set(qn("w:eastAsia"), nome)
        estilo.font.color.rgb = None

    fonte(d.styles["Normal"], "Times New Roman", 12)
    for nome, tam in (("Heading 1", 13), ("Heading 2", 12)):
        fonte(d.styles[nome], "Times New Roman", tam, True)
        d.styles[nome].paragraph_format.space_before = Pt(12)
        d.styles[nome].paragraph_format.space_after = Pt(0)
        d.styles[nome].paragraph_format.keep_with_next = True

    def runs(par, texto: str, nome="Times New Roman", tam=12, negrito=False):
        b = i = c = False
        for parte in re.split(r"(</?[bic]>)", texto):
            if parte in ("<b>", "</b>", "<i>", "</i>", "<c>", "</c>"):
                flag = parte.strip("</>")
                v = not parte.startswith("</")
                b, i, c = (v if flag == "b" else b), (v if flag == "i" else i), (v if flag == "c" else c)
            elif parte:
                r = par.add_run(parte.replace("&amp;", "&"))
                r.font.name = "Courier New" if c else nome
                r.font.size = Pt(10.5 if c else tam)
                r.bold, r.italic = negrito or b, i

    def paragrafo(texto="", alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, antes=6, recuo=None, **kw):
        p = d.add_paragraph()
        pf = p.paragraph_format
        pf.space_before, pf.space_after, p.alignment = Pt(antes), Pt(0), alinhamento
        if recuo is not None:
            pf.first_line_indent = Cm(recuo)
        if texto:
            runs(p, texto, **kw)
        return p

    centro = WD_ALIGN_PARAGRAPH.CENTER
    paragrafo(C.TITULO, centro, 12, tam=16, negrito=True)
    paragrafo(", ".join(C.AUTORES), centro, 12, negrito=True)
    for k, linha in enumerate(C.INSTITUICAO):
        paragrafo(linha, centro, 12 if k == 0 else 0)
    for e in C.EMAILS:
        paragrafo(e, centro, 6, nome="Courier New", tam=10)
    for rotulo, texto in (("Abstract. ", C.ABSTRACT), ("Resumo. ", C.RESUMO)):
        p = paragrafo("", WD_ALIGN_PARAGRAPH.JUSTIFY, 12)
        p.paragraph_format.left_indent = p.paragraph_format.right_indent = Cm(0.8)
        runs(p, rotulo, negrito=True)
        runs(p, texto)

    def legenda(texto: str, alinhamento=None):
        p = paragrafo("", centro if len(sem_marcacao(texto)) < 70 else WD_ALIGN_PARAGRAPH.JUSTIFY, 6)
        if len(sem_marcacao(texto)) >= 70:
            p.paragraph_format.left_indent = p.paragraph_format.right_indent = Cm(0.8)
        p.paragraph_format.space_after = Pt(6)
        runs(p, texto, nome="Arial", tam=10, negrito=True)
        return p

    def borda(celula, **lados):
        tcPr = celula._tc.get_or_add_tcPr()
        b = OxmlElement("w:tcBorders")
        for lado, tam in lados.items():
            e = OxmlElement(f"w:{lado}")
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(tam)); e.set(qn("w:color"), "000000")
            b.append(e)
        tcPr.append(b)

    primeiro = True
    for b in C.BLOCOS:
        tipo = b[0]
        if tipo in ("h1", "h2"):
            d.add_paragraph(b[1], style="Heading 1" if tipo == "h1" else "Heading 2")
            primeiro = True
        elif tipo == "p":
            paragrafo(expandir(b[1], figs), recuo=0 if primeiro else 1.27)
            primeiro = False
        elif tipo == "fig":
            p = paragrafo("", centro, 6)
            p.add_run().add_picture(str(FIGURAS / b[1]), width=Cm(b[3]))
            p.paragraph_format.keep_with_next = True
            legenda(f"Figura {figs[b[1].replace('.png', '')]}. {b[2]}")
        elif tipo == "tab":
            cab, linhas, larguras = tabelas_[b[1]]
            cap = legenda(f"Tabela {tabs[b[1]]}. {b[2]}")
            cap.paragraph_format.keep_with_next = True
            t = d.add_table(rows=1 + len(linhas), cols=len(cab))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            t.autofit = False
            for i, linha in enumerate([cab] + linhas):
                for j, valor in enumerate(linha):
                    cel = t.cell(i, j)
                    cel.width = Cm(larguras[j])
                    cel.text = ""
                    par = cel.paragraphs[0]
                    par.paragraph_format.space_before = par.paragraph_format.space_after = Pt(1)
                    runs(par, str(valor), tam=9.5, negrito=(i == 0))
                    lados = {}
                    if i == 0:
                        lados.update(top=8, bottom=4)
                    if i == len(linhas):
                        lados.update(bottom=8)
                    if lados:
                        borda(cel, **lados)
            paragrafo("", antes=0)
        elif tipo == "ref":
            p = paragrafo(b[1], WD_ALIGN_PARAGRAPH.LEFT, 6)
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.5), Cm(-0.5)

    destino = SAIDA / "EquiDados_Relatorio_SBC.docx"
    d.core_properties.title, d.core_properties.author = C.TITULO, ", ".join(C.AUTORES)
    d.save(str(destino))
    return destino


def contar_paginas(pdf: Path) -> int:
    from pypdf import PdfReader
    return len(PdfReader(str(pdf)).pages)


if __name__ == "__main__":
    extrair_figuras()
    figs, tabs = numeracao()
    t = tabelas()
    pdf = gerar_pdf(tabs, figs, t)
    docx = gerar_docx(tabs, figs, t)
    print(f"PDF: {pdf} ({contar_paginas(pdf)} páginas)\nDOCX: {docx}")
