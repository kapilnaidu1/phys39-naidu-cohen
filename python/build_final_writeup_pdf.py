#!/usr/bin/env python3
"""
Build docs/F1_Naidu_Cohen_writeup.pdf from
docs/assessments/final_thermal_transport_analysis.md.

    python3 python/build_final_writeup_pdf.py --commit <frozen commit hash>
                                              (run from the repository root)

The Markdown file is the only source of the text; this script lays it out in
the same style as python/build_a5_pdf.py (DejaVu Serif, grid tables with a grey
header row, an "n / N" footer). The line "Frozen commit: FROZEN_COMMIT" in the
Markdown is replaced by the hash given with --commit, which is also printed in
the footer of every page, so the PDF cites exactly one commit. Without
--commit the current HEAD is used and the script says so.

Markdown subset understood: "# " title followed by a metadata block, "## " and
"### " headings, paragraphs (wrapped lines are joined), "- " bullets with
"  - " sub-bullets, "1. " numbered items, pipe tables, fenced code blocks,
images followed by a "**Figure n.**" caption, **bold**, *italic*, `code`.
Characters missing from DejaVu Serif are drawn in DejaVu Sans.
"""

import argparse
import os
import re
import subprocess

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, Preformatted, KeepTogether)

SRC = "docs/assessments/final_thermal_transport_analysis.md"
OUT = "docs/F1_Naidu_Cohen_writeup.pdf"
PLACEHOLDER = "FROZEN_COMMIT"

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
HEADER_FILL = colors.HexColor("#ECECEC")
GRID = colors.HexColor("#999999")
GREY = colors.HexColor("#555555")
MARGIN = 57
TEXT_WIDTH = letter[0] - 2 * MARGIN
MAX_FIG_HEIGHT = 6.1 * inch


def register_fonts():
    faces = [("DJSerif", "DejaVuSerif.ttf"),
             ("DJSerif-Bold", "DejaVuSerif-Bold.ttf"),
             ("DJSerif-Italic", "DejaVuSerif-Italic.ttf"),
             ("DJSerif-BoldItalic", "DejaVuSerif-BoldItalic.ttf"),
             ("DJMono", "DejaVuSansMono.ttf"),
             ("DJSans", "DejaVuSans.ttf")]
    for name, filename in faces:
        path = os.path.join(FONT_DIR, filename)
        if not os.path.exists(path):
            raise SystemExit(f"DejaVu fonts not found in {FONT_DIR}.")
        pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily("DJSerif", normal="DJSerif",
                                  bold="DJSerif-Bold", italic="DJSerif-Italic",
                                  boldItalic="DJSerif-BoldItalic")


register_fonts()
SERIF, SERIF_B, MONO, SANS = "DJSerif", "DJSerif-Bold", "DJMono", "DJSans"
SERIF_CHARS = set(pdfmetrics.getFont(SERIF).face.charToGlyph)
SANS_CHARS = set(pdfmetrics.getFont(SANS).face.charToGlyph)

title_style = ParagraphStyle("title", fontName=SERIF_B, fontSize=15.5, leading=19,
                             spaceAfter=7)
meta = ParagraphStyle("meta", fontName=SERIF, fontSize=8.6, leading=11.4)
h1 = ParagraphStyle("h1", fontName=SERIF_B, fontSize=11, leading=13.4,
                    spaceBefore=9, spaceAfter=3, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName=SERIF_B, fontSize=9.6, leading=12,
                    spaceBefore=6, spaceAfter=2, keepWithNext=1)
body = ParagraphStyle("body", fontName=SERIF, fontSize=8.8, leading=11.4,
                      spaceAfter=4)
bullet1 = ParagraphStyle("bullet1", parent=body, leftIndent=12, bulletIndent=2,
                         bulletFontName=SERIF, spaceAfter=2.5)
bullet2 = ParagraphStyle("bullet2", parent=body, leftIndent=24, bulletIndent=14,
                         bulletFontName=SERIF, spaceAfter=2)
numbered = ParagraphStyle("numbered", parent=body, leftIndent=14, bulletIndent=0,
                          bulletFontName=SERIF, spaceAfter=2.5)
cap = ParagraphStyle("cap", fontName=SERIF, fontSize=7.9, leading=10.0,
                     textColor=GREY, spaceBefore=2, spaceAfter=7)
mono = ParagraphStyle("mono", fontName=MONO, fontSize=7.8, leading=10.2,
                      leftIndent=14, spaceBefore=1, spaceAfter=5)


def fallback_glyphs(text):
    """Wrap characters that DejaVu Serif lacks in DejaVu Sans."""
    out = []
    for ch in text:
        if ord(ch) > 127 and ord(ch) not in SERIF_CHARS and ord(ch) in SANS_CHARS:
            out.append(f'<font name="{SANS}">{ch}</font>')
        else:
            out.append(ch)
    return "".join(out)


def inline(text):
    """Markdown inline markup to ReportLab paragraph markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    for tag, rl in (("sub", "sub"), ("sup", "super")):
        text = text.replace(f"&lt;{tag}&gt;", f"<{rl}>")
        text = text.replace(f"&lt;/{tag}&gt;", f"</{rl}>")
    text = fallback_glyphs(text)
    text = re.sub(r"`([^`]+)`", rf'<font name="{MONO}">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", text)
    return text


def table(rows):
    ncol = len(rows[0])
    size = 7.6 if ncol <= 5 else 7.0
    th = ParagraphStyle("th", fontName=SERIF_B, fontSize=size, leading=size + 2.3)
    td = ParagraphStyle("td", fontName=SERIF, fontSize=size, leading=size + 2.3)
    lengths = [max(len(re.sub(r"[`*]", "", r[i])) for r in rows) for i in range(ncol)]
    weights = [min(n, 46) + 6 for n in lengths]
    widths = [TEXT_WIDTH * w / sum(weights) for w in weights]
    data = [[Paragraph(inline(c), th) for c in rows[0]]]
    data += [[Paragraph(inline(c), td) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths, hAlign="LEFT", repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_FILL),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.2),
    ]))
    return t


def image(rel_path):
    path = os.path.normpath(os.path.join(os.path.dirname(SRC), rel_path))
    if not os.path.exists(path):
        raise SystemExit(f"{path} not found. Run python3 python/analysis/reproduce_c6.py first.")
    img = Image(path)
    img._restrictSize(TEXT_WIDTH, MAX_FIG_HEIGHT)
    img.hAlign = "CENTER"
    return img


def git(*args):
    try:
        return subprocess.check_output(["git", *args], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def is_block_start(line):
    s = line.lstrip()
    return (not s or line.startswith("#") or line.startswith("```") or line.startswith("|")
            or line.startswith("![") or s.startswith("- ") or re.match(r"\d+\. ", s) is not None
            or line.startswith("**Figure"))


def story(commit):
    lines = open(SRC, encoding="utf-8").read().splitlines()
    s = []
    assert lines[0].startswith("# ")
    s.append(Paragraph(inline(lines[0][2:]), title_style))
    i = 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    while i < len(lines) and lines[i].strip():
        s.append(Paragraph(inline(lines[i].rstrip().replace(PLACEHOLDER, commit)), meta))
        i += 1
    s.append(Paragraph("Markdown source: " + inline(f"`{SRC}`"), meta))
    s.append(Spacer(1, 6))

    pending_image = None
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if line.startswith("### "):
            s.append(Paragraph(inline(line[4:]), h2))
            i += 1
        elif line.startswith("## "):
            s.append(Paragraph(inline(line[3:]), h1))
            i += 1
        elif line.startswith("```"):
            j = i + 1
            block = []
            while not lines[j].startswith("```"):
                block.append(lines[j])
                j += 1
            s.append(Preformatted("\n".join(block), mono))
            i = j + 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            s.append(table(rows))
            s.append(Spacer(1, 5))
        elif line.startswith("!["):
            m = re.match(r"!\[[^\]]*\]\(([^)]+)\)", line)
            pending_image = image(m.group(1))
            i += 1
        else:
            # a list item or paragraph, plus its wrapped continuation lines
            indent = len(line) - len(line.lstrip())
            text = stripped
            i += 1
            while i < len(lines) and lines[i].strip() and not is_block_start(lines[i]):
                text += " " + lines[i].strip()
                i += 1
            num = re.match(r"(\d+)\. (.*)", text)
            if text.startswith("- "):
                style = bullet2 if indent >= 2 else bullet1
                s.append(Paragraph(inline(text[2:]), style,
                                   bulletText="–" if indent >= 2 else "•"))
            elif num:
                s.append(Paragraph(inline(num.group(2)), numbered,
                                   bulletText=num.group(1) + "."))
            elif text.startswith("**Figure") and pending_image is not None:
                s.append(KeepTogether([pending_image, Paragraph(inline(text), cap)]))
                pending_image = None
            else:
                s.append(Paragraph(inline(text), body))
    if pending_image is not None:
        s.append(pending_image)
    return s


class Footer:
    def __init__(self, commit):
        self.commit = commit
        self.total = None
        self.count = 0

    def __call__(self, canvas, doc):
        self.count = max(self.count, doc.page)
        label = f"{doc.page} / {self.total}" if self.total else str(doc.page)
        canvas.saveState()
        canvas.setFont(SERIF, 8)
        canvas.setFillColor(GREY)
        canvas.drawString(MARGIN, 0.40 * inch,
                          f"Naidu and Cohen, F1 write-up. Frozen commit {self.commit}")
        canvas.setFillColor(colors.black)
        canvas.drawRightString(letter[0] - MARGIN, 0.40 * inch, label)
        canvas.restoreState()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", help="frozen commit hash to cite (default: current HEAD)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    commit = a.commit
    if not commit:
        commit = git("rev-parse", "--short", "HEAD") or "unknown"
        print(f"no --commit given; citing the current HEAD {commit}")
    full = git("rev-parse", "--verify", "--quiet", commit + "^{commit}")
    if not full:
        print(f"warning: {commit} is not a commit in this repository")

    footer = Footer(commit)
    for pass_number in (1, 2):
        doc = SimpleDocTemplate(
            a.out, pagesize=letter, leftMargin=MARGIN, rightMargin=MARGIN,
            topMargin=MARGIN, bottomMargin=0.62 * inch,
            title="Thermal conductivity and side heat loss of a 6061-T6 rod by the Angstrom method",
            author="Kapil Naidu and Samuel Cohen",
            subject="Phys 39 Module 8 Part II, F1 write-up")
        doc.build(story(commit), onFirstPage=footer, onLaterPages=footer)
        if pass_number == 1:
            footer.total = footer.count
    print(f"wrote {a.out}, {footer.total} pages, frozen commit {commit}")


if __name__ == "__main__":
    main()
