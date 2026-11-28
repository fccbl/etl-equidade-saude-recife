"""Base comum das apresentacoes do EquiDados (paleta, helpers, logo, rodape, prints das telas, verificacao de texto).

Cada deck (gerar_00_geral.py, gerar_01_solucao.py, ...) importa este modulo, monta os slides e chama fechar().
Uso:  pip install python-pptx;  python -m docs.apresentacao.gerar_01_solucao   (a partir da raiz do repositorio)
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parents[2]
IMG = Path(__file__).resolve().parent / "img"
LOGO = RAIZ / "src" / "app" / "assets" / "logo.png"
FIG = RAIZ / "docs" / "relatorio" / "figuras"

DARK, TEAL, CORAL, GOLD, SAGE, GREY, INK, MIST, WHITE = "0B3C49", "0F7C8C", "E4572E", "F2B544", "5B8E7D", "6B7B84", "1F2A30", "EEF4F5", "FFFFFF"
ROXO = "4B1D8F"            # roxo da logo e das metricas do app
AVISOS: list[str] = []     # estouros de texto estimados (impressos no fim)


def rgb(h):
    return RGBColor.from_string(h)


def lines(items):
    """Lista de textos -> lista de paragrafos (para text(..., bullets=True))."""
    return [[(t, {})] for t in items]


class Deck:
    def __init__(self, rodape="EquiDados · Equidade em saúde no Recife"):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(13.333), Inches(7.5)
        self.blank = self.prs.slide_layouts[6]
        self.n = 0
        self.rodape = rodape

    # ------------------------------------------------------------------ primitivas
    def box(self, s, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, linha=None):
        sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        if linha:
            sh.line.color.rgb = rgb(linha)
            sh.line.width = Pt(1)
        else:
            sh.line.fill.background()
        sh.shadow.inherit = False
        if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = 0.06
        return sh

    def text(self, s, x, y, w, h, runs, size=14, color=INK, bold=False, font="Calibri", align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, italic=False, bullets=False, space=6):
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = anchor
        paras = runs if isinstance(runs, list) and runs and isinstance(runs[0], list) else [runs if isinstance(runs, list) else [(runs, {})]]
        total_linhas = 0
        for i, par in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            if bullets:
                p.space_after = Pt(space)
            chars, tam = 0, size
            for item in par:
                t, o = item if isinstance(item, tuple) else (item, {})
                r = p.add_run()
                r.text = ("•  " if bullets and item is par[0] else "") + t
                f = r.font
                f.name = o.get("font", font)
                f.size = Pt(o.get("size", size))
                f.bold = o.get("bold", bold)
                f.italic = o.get("italic", italic)
                f.color.rgb = rgb(o.get("color", color))
                chars += len(r.text)
                tam = max(tam, o.get("size", size))
            por_linha = max(1, int(w * 72 / (tam * 0.5)))          # ~0,5 em de largura media por caractere
            total_linhas += max(1, -(-chars // por_linha)) * (tam * 1.2 + (space if bullets else 0)) / 72
        if total_linhas > h * 1.04:
            AVISOS.append(f"slide {self.n}: texto estimado em {total_linhas:.2f} pol. para caixa de {h:.2f} pol.: {str(paras[0][0])[:50]}")
        return tb

    def badge(self, s, x, y, t, fill=TEAL):
        b = self.box(s, x, y, 0.55, 0.55, fill, MSO_SHAPE.OVAL)
        tf = b.text_frame
        tf.margin_left = tf.margin_right = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(t)
        r.font.size = Pt(18)
        r.font.bold = True
        r.font.color.rgb = rgb(WHITE)
        r.font.name = "Calibri"
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    def seta(self, s, x, y, w=0.45, h=0.3, cor=GREY):
        self.box(s, x, y, w, h, cor, MSO_SHAPE.RIGHT_ARROW)

    def tela(self, s, arquivo, x, y, w, legenda=None):
        """Print de uma tela do app, com moldura. Altura proporcional (1440x900)."""
        h = w * 900 / 1440
        self.box(s, x - 0.06, y - 0.06, w + 0.12, h + 0.12, "D5DEE1")
        s.shapes.add_picture(str(IMG / arquivo), Inches(x), Inches(y), Inches(w), Inches(h))
        if legenda:
            self.text(s, x, y + h + 0.12, w, 0.3, legenda, size=12, color=GREY, italic=True, align=PP_ALIGN.CENTER)
        return h

    def imagem(self, s, caminho, x, y, w):
        return s.shapes.add_picture(str(caminho), Inches(x), Inches(y), Inches(w))

    # ------------------------------------------------------------------ slides
    def novo(self, titulo, notas, escuro=False, capa=False, sub=None):
        s = self.prs.slides.add_slide(self.blank)
        self.n += 1
        bg = s.background.fill
        bg.solid()
        bg.fore_color.rgb = rgb(DARK if (escuro or capa) else WHITE)
        if titulo:
            self.text(s, 0.7, 0.4, 11.9, 0.9, titulo, size=30, bold=True, font="Cambria", color=WHITE if escuro else DARK, anchor=MSO_ANCHOR.MIDDLE)
        if sub:
            self.text(s, 0.7, 1.25, 11.9, 0.4, sub, size=15, color=MIST if escuro else GREY)
        if not capa and not escuro:
            if LOGO.exists():
                s.shapes.add_picture(str(LOGO), Inches(0.7), Inches(6.98), height=Inches(0.36))
            self.text(s, 2.55, 7.07, 8, 0.3, self.rodape, size=10, color=GREY)
            self.text(s, 12.1, 7.05, 0.6, 0.3, str(self.n), size=10, color=GREY, align=PP_ALIGN.RIGHT)
        s.notes_slide.notes_text_frame.text = notas
        return s

    def capa(self, titulo, subtitulo, linha, notas, integrantes="Integrantes: COMPLETAR"):
        s = self.novo(None, notas, capa=True)
        self.box(s, 9.8, -1.6, 5.2, 5.2, TEAL, MSO_SHAPE.OVAL)
        self.box(s, 11.0, 4.6, 3.4, 3.4, CORAL, MSO_SHAPE.OVAL)
        if LOGO.exists():
            self.box(s, 0.8, 0.7, 3.65, 1.35, WHITE)
            s.shapes.add_picture(str(LOGO), Inches(1.0), Inches(0.82), height=Inches(1.1))
        self.text(s, 0.8, 2.5, 9, 1.2, titulo, size=48, bold=True, font="Cambria", color=WHITE)
        self.text(s, 0.8, 3.85, 8.6, 1.2, subtitulo, size=24, color=MIST)
        self.text(s, 0.8, 5.55, 9, 0.4, linha, size=16, color=MIST)
        self.text(s, 0.8, 6.05, 9, 0.4, integrantes, size=14, color=GOLD)
        return s

    def cartao(self, s, x, y, w, h, titulo, corpo, num=None, cor=TEAL, fundo=MIST, tam_titulo=18, tam_corpo=14):
        self.box(s, x, y, w, h, fundo)
        dx = 0.2
        if num is not None:
            self.badge(s, x + 0.2, y + 0.2, num, cor)
            dx = 0.95
        self.text(s, x + dx, y + 0.2, w - dx - 0.2, 0.55, titulo, size=tam_titulo, bold=True, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
        self.text(s, x + 0.25, y + 0.95, w - 0.5, h - 1.05, corpo, size=tam_corpo, color=INK)

    def fechar(self, destino):
        destino = Path(destino)
        self.prs.save(str(destino))
        print(f"{destino.name}: {self.n} slides")
        for a in AVISOS:
            print("  AVISO", a)
        AVISOS.clear()
