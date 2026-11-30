#!/usr/bin/env python3
"""
Edited Word copy of the A5 back to the Markdown dialect that build_a5_cohen_pdf.py reads.  SAMMY.

    python3 python/a5_docx_to_md.py IN.docx --out docs/assessments/a5_angstrom_derivation_plan_cohen.md [--compare OLD.md]

Reads what build_a5_cohen_docx.py writes (Title, Heading 1/2, bullets, bold/italic/sub/sup/code runs, pipe tables, figure paragraphs)
and what Word adds when the text is edited (hyperlinks, tracked insertions, bullets with numbering). The three lines that the
builders generate themselves (git checkpoint, commit URL, Markdown source) are dropped. Figures are matched to the PNG files of
docs/figures/module_08_sammy by content; an unknown picture is saved next to them. --compare prints the paragraphs that differ.
"""

import argparse
import difflib
import hashlib
import os
import re
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

CODE_FONTS = {"Menlo", "Courier New", "Courier", "Consolas", "Monaco", "DejaVu Sans Mono"}
GENERATED = ("Git checkpoint:", "Markdown source:", "https://github.com/")
ALT = {"a5_fig1_control": "Boundary control", "a5_fig2_lengths": "Characteristic lengths", "a5_fig3_spatial": "Spatial fits",
       "a5_fig4_comparison": "Matched comparison"}
W = lambda tag: qn("w:" + tag)


def on(el):
    return el is not None and el.get(W("val")) not in ("0", "false", "off", "none")


def run_text(r):
    out = []
    for ch in r:
        if ch.tag == W("t"):
            out.append(ch.text or "")
        elif ch.tag in (W("tab"), W("br"), W("cr")):
            out.append(" ")
        elif ch.tag == W("noBreakHyphen"):
            out.append("-")
    return "".join(out)


def run_fmt(r):
    rpr = r.find(W("rPr"))
    if rpr is None:
        return (False, False, None, False)
    va = rpr.find(W("vertAlign"))
    rf = rpr.find(W("rFonts"))
    return (on(rpr.find(W("b"))), on(rpr.find(W("i"))), va.get(W("val")) if va is not None else None,
            rf is not None and (rf.get(W("ascii")) or rf.get(W("hAnsi"))) in CODE_FONTS)


def wrap(text, fmt, plain=False):
    bold, italic, vert, code = fmt
    if not text.strip():
        return text
    lead, trail, core = text[:len(text) - len(text.lstrip())], text[len(text.rstrip()):], text.strip()
    if plain:
        return lead + core + trail
    if code:
        core = "`" + core.replace("`", "'") + "`"
    elif vert == "subscript":
        core = f"<sub>{core}</sub>"
    elif vert == "superscript":
        core = f"<sup>{core}</sup>"
    if bold:
        core = f"**{core.replace('*', '')}**" if not code else core
    elif italic:
        core = f"*{core.replace('*', '')}*" if not code else core
    return lead + core + trail


def inline(p_el, plain=False, no_bold=False):
    """Markdown of the runs of one paragraph element, in document order (hyperlinks and insertions included)."""
    parts = []
    for r in p_el.iter(W("r")):
        t = run_text(r)
        if not t:
            continue
        f = run_fmt(r)
        if no_bold:
            f = (False,) + f[1:]
        if parts and parts[-1][0] == f:
            parts[-1][1] += t
        else:
            parts.append([f, t])
    text = "".join(wrap(t, f, plain) for f, t in parts)
    text = re.sub(r"\*\*\s+\*\*", " ", text)                     # two adjacent bold runs are one bold phrase
    return re.sub(r"[ \t\u00a0]+", " ", text).strip()


def figure_name(blob, figdir, counter, saved):
    h = hashlib.sha1(blob).hexdigest()
    for fn in sorted(os.listdir(figdir)):
        if fn.startswith("a5_fig") and fn.endswith(".png"):
            with open(os.path.join(figdir, fn), "rb") as fh:
                if hashlib.sha1(fh.read()).hexdigest() == h:
                    return fn
    fn = f"a5_user_fig{counter}.png"
    with open(os.path.join(figdir, fn), "wb") as fh:
        fh.write(blob)
    saved.append(fn)
    return fn


def convert(path, figdir):
    doc = Document(path)
    blocks, saved = [], []
    meta, in_meta, nfig = [], False, 0
    for child in doc.element.body.iterchildren():
        if child.tag == W("p"):
            para = Paragraph(child, doc)
            style = para.style.name if para.style is not None else "Normal"
            blips = child.findall(".//" + qn("a:blip"))
            for b in blips:
                rid = b.get(qn("r:embed"))
                nfig += 1
                fn = figure_name(doc.part.related_parts[rid].blob, figdir, nfig, saved)
                blocks.append(("img", f"![{ALT.get(fn[:-4], 'Figure')}](../figures/module_08_sammy/{fn})"))
            text = inline(child)
            plain = inline(child, plain=True)
            if not plain:
                continue
            if style == "Title":
                blocks.append(("title", "# " + plain))
                in_meta = True
            elif style.startswith("Heading"):
                level = 2 if style.endswith("1") else 3
                blocks.append(("h", "#" * level + " " + re.sub(r"<[^>]+>", "", plain)))
                in_meta = False
            elif in_meta:
                if not plain.startswith(GENERATED):
                    blocks.append(("meta", plain + "  "))
            elif style.startswith("List") or child.find(".//" + W("numPr")) is not None:
                blocks.append(("li", "- " + text))
            else:
                blocks.append(("p", text))
        elif child.tag == W("tbl"):
            tbl = Table(child, doc)
            rows = []
            for ri, row in enumerate(tbl.rows):
                cells = []
                seen = set()
                for c in row.cells:
                    if id(c._tc) in seen:
                        continue
                    seen.add(id(c._tc))
                    cells.append(" ".join(inline(p._p, no_bold=(ri == 0)) for p in c.paragraphs).replace("|", "/").strip())
                rows.append(cells)
            ncol = max(len(r) for r in rows)
            rows = [r + [""] * (ncol - len(r)) for r in rows]
            lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * ncol] + ["| " + " | ".join(r) + " |" for r in rows[1:]]
            blocks.append(("tbl", "\n".join(lines)))
    out, prev = [], None
    for kind, text in blocks:
        if kind == "meta" and prev == "meta":
            out[-1] += "\n" + text
        else:
            out.append(text)
        prev = kind
    return "\n\n".join(out) + "\n", saved


def para_list(md):
    """The paragraphs of a Markdown file as the PDF builder sees them: soft-wrapped lines joined, one entry per block."""
    lines, res, cur = md.splitlines(), [], []
    for ln in lines + [""]:
        if ln.strip() and not ln.startswith(("#", "|", "![", "- ")):
            cur.append(ln.strip())
            continue
        if cur:
            res.append(" ".join(cur))
            cur = []
        if ln.strip():
            res.append(ln.strip())
    return [re.sub(r"\s+", " ", r) for r in res]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--out", required=True)
    ap.add_argument("--figdir", default="docs/figures/module_08_sammy")
    ap.add_argument("--compare")
    a = ap.parse_args()
    md, saved = convert(a.docx, a.figdir)
    open(a.out, "w", encoding="utf-8").write(md)
    print("wrote", a.out, len(md.split()), "words", ("; new figures: " + ", ".join(saved)) if saved else "")
    if a.compare:
        old, new = para_list(open(a.compare, encoding="utf-8").read()), para_list(md)
        sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
        changed = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            changed += 1
            print(f"--- {tag}: old[{i1}:{i2}] -> new[{j1}:{j2}]")
            for t in old[i1:i2]:
                print("  OLD:", t[:900])
            for t in new[j1:j2]:
                print("  NEW:", t[:900])
        print("blocks:", len(old), "->", len(new), "| differing regions:", changed)
