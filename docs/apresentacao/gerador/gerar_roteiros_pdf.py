"""Gera um PDF (A4) de cada roteiro em docs/apresentacao/roteiros/*.md.
Uso (raiz do repositorio):  pip install reportlab;  python -m docs.apresentacao.gerador.gerar_roteiros_pdf
Usa a fonte Calibri do Windows.
"""
import re, glob, sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
F="C:/Windows/Fonts/"
for n,f in [("Cal","calibri.ttf"),("Cal-B","calibrib.ttf"),("Cal-I","calibrii.ttf"),("Cal-BI","calibriz.ttf")]:
    pdfmetrics.registerFont(TTFont(n,F+f))
pdfmetrics.registerFontFamily("Cal",normal="Cal",bold="Cal-B",italic="Cal-I",boldItalic="Cal-BI")
DARK=colors.HexColor("#0B3C49"); TEAL=colors.HexColor("#0F7C8C"); GREY=colors.HexColor("#6B7B84")
H1=ParagraphStyle("h1",fontName="Cal-B",fontSize=20,leading=24,textColor=DARK,spaceAfter=6)
H2=ParagraphStyle("h2",fontName="Cal-B",fontSize=13.5,leading=17,textColor=TEAL,spaceBefore=12,spaceAfter=3)
P=ParagraphStyle("p",fontName="Cal",fontSize=12,leading=17,spaceAfter=5)
S=ParagraphStyle("s",parent=P,textColor=GREY,fontSize=11)
B=ParagraphStyle("b",parent=P,leftIndent=14,bulletIndent=2,spaceAfter=3)
def inl(t):
    t=t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    t=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",t)
    t=re.sub(r"`(.+?)`",r"<font name='Courier' size='10.5'>\1</font>",t)
    t=re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])",r"<i>\1</i>",t)
    return t
def rod(c,d):
    c.saveState(); c.setFont("Cal",9); c.setFillColor(GREY)
    c.drawString(2.2*cm,1.2*cm,"EquiDados · roteiro de apresentação"); c.drawRightString(A4[0]-2.2*cm,1.2*cm,str(d.page)); c.restoreState()
RAIZ_ROT = Path(__file__).resolve().parent.parent / "roteiros"
for f in sorted(glob.glob(str(RAIZ_ROT / "*.md"))):
    el=[]; blocos=[]
    for ln in Path(f).read_text(encoding="utf-8").splitlines():
        ln=ln.rstrip()
        if not ln: continue
        if ln.startswith("# "): el.append(Paragraph(inl(ln[2:]),H1))
        elif ln.startswith("## "): el.append(Paragraph(inl(ln[3:]),H2))
        elif ln.startswith("- "): el.append(Paragraph(inl(ln[2:]),B,bulletText="•"))
        elif ln.startswith("*(") : el.append(Paragraph(inl(ln),S))
        elif ln.startswith("Público") or ln.startswith("Fala corrida"): el.append(Paragraph(inl(ln),S))
        else: el.append(Paragraph(inl(ln),P))
    out=Path(f).with_suffix(".pdf")
    SimpleDocTemplate(str(out),pagesize=A4,leftMargin=2.2*cm,rightMargin=2.2*cm,topMargin=2*cm,bottomMargin=2*cm,title=out.stem,author="EquiDados").build(el,onFirstPage=rod,onLaterPages=rod)
    print(out.name)
