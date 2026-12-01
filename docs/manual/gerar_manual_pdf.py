"""Gera docs/manual/MANUAL_DO_USUARIO.pdf a partir de MANUAL_DO_USUARIO.md (A4, com imagens e tabelas).
Uso (raiz do repositorio):  pip install reportlab pillow;  python -m docs.manual.gerar_manual_pdf
Usa a fonte Calibri do Windows. Imagens: ![legenda](caminho relativo ao .md).
"""
import re
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

PASTA = Path(__file__).resolve().parent
MD = PASTA / "MANUAL_DO_USUARIO.md"
SAIDA = PASTA / "MANUAL_DO_USUARIO.pdf"
FONTES = "C:/Windows/Fonts/"
for nome, arq in [("Cal", "calibri.ttf"), ("Cal-B", "calibrib.ttf"), ("Cal-I", "calibrii.ttf"), ("Cal-BI", "calibriz.ttf")]:
    pdfmetrics.registerFont(TTFont(nome, FONTES + arq))
pdfmetrics.registerFontFamily("Cal", normal="Cal", bold="Cal-B", italic="Cal-I", boldItalic="Cal-BI")

DARK, TEAL, GREY, MIST = colors.HexColor("#0B3C49"), colors.HexColor("#0F7C8C"), colors.HexColor("#6B7B84"), colors.HexColor("#EEF4F5")
LARG = A4[0] - 4.4 * cm
H1 = ParagraphStyle("h1", fontName="Cal-B", fontSize=26, leading=30, textColor=DARK, spaceAfter=4)
H2 = ParagraphStyle("h2", fontName="Cal-B", fontSize=16, leading=20, textColor=TEAL, spaceBefore=16, spaceAfter=5, keepWithNext=1)
H3 = ParagraphStyle("h3", fontName="Cal-B", fontSize=12.5, leading=16, textColor=DARK, spaceBefore=10, spaceAfter=3, keepWithNext=1)
P = ParagraphStyle("p", fontName="Cal", fontSize=11.5, leading=16, spaceAfter=5)
SUB = ParagraphStyle("sub", parent=P, fontSize=13, textColor=GREY, spaceAfter=14)
B = ParagraphStyle("b", parent=P, leftIndent=14, bulletIndent=2, spaceAfter=3)
CAP = ParagraphStyle("cap", parent=P, fontSize=9.5, textColor=GREY, alignment=1, spaceAfter=8)
CEL = ParagraphStyle("cel", parent=P, fontSize=10, leading=13, spaceAfter=0)
CELH = ParagraphStyle("celh", parent=CEL, fontName="Cal-B", textColor=colors.white)


def inl(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<font name='Courier' size='9.5'>\1</font>", t)
    t = re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])", r"<i>\1</i>", t)
    return re.sub(r"(https?://[^\s<)]+[^\s<).,])", r"<font color='#0F7C8C'>\1</font>", t)


def tabela(linhas):
    cab, *corpo = [[c.strip() for c in l.strip().strip("|").split("|")] for l in linhas if not re.match(r"^\|[\s:|-]+\|$", l.strip())]
    n = len(cab)
    dados = [[Paragraph(inl(c), CELH) for c in cab]] + [[Paragraph(inl(c), CEL) for c in l + [""] * (n - len(l))] for l in corpo]
    larg = [LARG * w for w in (.15, .33, .19, .33)] if cab[0] == "Site" else [LARG / n] * n
    t = Table(dados, colWidths=larg, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), DARK), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, MIST]), ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#C9D5D9")),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return KeepTogether([t])


def imagem(caminho, legenda):
    arq = (PASTA / caminho).resolve()
    w, h = PILImage.open(arq).size
    larg = min(LARG, 15.5 * cm)
    alt = larg * h / w
    if alt > 9 * cm:
        alt, larg = 9 * cm, 9 * cm * w / h
    return KeepTogether([Image(str(arq), larg, alt), Paragraph(inl(legenda), CAP)])


def rodape(c, d):
    c.saveState(); c.setFont("Cal", 9); c.setFillColor(GREY)
    c.drawString(2.2 * cm, 1.2 * cm, "EquiDados · manual do usuário"); c.drawRightString(A4[0] - 2.2 * cm, 1.2 * cm, str(d.page)); c.restoreState()


def montar():
    el, buf, primeiro = [], [], True
    linhas = MD.read_text(encoding="utf-8").splitlines()

    def soltar():
        if buf:
            el.append(tabela(buf)); el.append(Spacer(1, 8)); buf.clear()

    for ln in linhas:
        ln = ln.rstrip()
        if ln.startswith("|"):
            buf.append(ln); continue
        soltar()
        if not ln:
            continue
        m = re.match(r"!\[(.*)\]\((.*)\)", ln)
        if ln.startswith("# "):
            el += [Spacer(1, 4 * cm), Paragraph(inl(ln[2:]), H1)]
        elif ln.startswith("## "):
            if ln.startswith("## 3."):
                el.append(PageBreak())
            el.append(Paragraph(inl(ln[3:]), H2))
        elif ln.startswith("### "):
            el.append(Paragraph(inl(ln[4:]), H3))
        elif m:
            el.append(imagem(m.group(2), m.group(1)))
        elif ln.startswith("- "):
            el.append(Paragraph(inl(ln[2:]), B, bulletText="•"))
        elif re.match(r"^\d+\. ", ln):
            num, resto = ln.split(". ", 1)
            el.append(Paragraph(inl(resto), B, bulletText=num + "."))
        else:
            el.append(Paragraph(inl(ln), SUB if primeiro else P))
            primeiro = False if primeiro else primeiro
        if ln.startswith("# "):
            primeiro = True
    soltar()
    return el


if __name__ == "__main__":
    SimpleDocTemplate(str(SAIDA), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                      title="EquiDados: manual do usuário", author="EquiDados").build(montar(), onFirstPage=rodape, onLaterPages=rodape)
    print(SAIDA.name)
