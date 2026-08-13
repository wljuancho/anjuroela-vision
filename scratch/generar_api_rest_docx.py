"""Genera API_REST_Angel_Vision_v1.0.docx a partir del Markdown canónico.

Convierte de forma genérica el documento API_REST_Angel_Vision_v1.0.md
(títulos, tablas, listas, bloques de código, negritas y código en línea) a DOCX,
siguiendo el estilo de los demás entregables de documentacion/.
"""

import os
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "..", "documentacion", "API_REST_Angel_Vision_v1.0.md")
OUT = os.path.join(BASE, "..", "documentacion", "API_REST_Angel_Vision_v1.0.docx")

ACCENT = RGBColor(0x1F, 0x4E, 0x79)
CODE_BG = "F2F2F2"
HEAD_BG = "1F4E79"
INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")

BOLD_TITLE = "Angel Vision API REST"


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_runs(paragraph, text):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:cs"), "Consolas")
            run.font.size = Pt(9)
        else:
            paragraph.add_run(part)


def add_paragraph(doc, text, style=None):
    p = doc.add_paragraph(style=style)
    add_runs(p, text)
    return p


def add_code_block(doc, lines):
    for line in lines:
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:cs"), "Consolas")
        run.font.size = Pt(8)
        p.paragraph_format.space_after = Pt(0)


def add_table(doc, rows):
    if not rows:
        return
    header = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    body = []
    for row in rows[1:]:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        body.append(cells)
    n_cols = len(header)
    n_rows = 1 + len(body)
    table = doc.add_table(rows=n_rows, cols=n_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = True
    for j, text in enumerate(header):
        cell = table.cell(0, j)
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(7)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade_cell(cell, HEAD_BG)
    for i, row in enumerate(body, start=1):
        for j in range(n_cols):
            text = row[j] if j < len(row) else ""
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            add_runs(p, text)
            for run in p.runs:
                run.font.size = Pt(7)
    for j in range(n_cols):
        table.columns[j].width = None
    return table


def main():
    with open(SRC, "r", encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    doc = Document()
    for section in doc.sections:
        section.left_margin = Pt(36)
        section.right_margin = Pt(36)

    default_style = doc.styles["Normal"]
    default_style.font.size = Pt(10)

    title = doc.add_heading(level=0)
    run = title.add_run(BOLD_TITLE)
    run.font.color.rgb = ACCENT

    i = 0
    in_code = False
    code_lines = []
    while i < len(lines):
        line = lines[i]

        if line.strip().startswith("```"):
            if in_code:
                add_code_block(doc, code_lines)
                code_lines = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        stripped = line.strip()

        if not stripped:
            i += 1
            continue
        if stripped == "---":
            i += 1
            continue

        if stripped.startswith("#### "):
            add_paragraph(doc, stripped[5:], style="List Bullet").style = None
            h = doc.add_heading(level=3)
            add_runs(h, stripped[5:])
        elif stripped.startswith("### "):
            h = doc.add_heading(level=2)
            add_runs(h, stripped[4:])
        elif stripped.startswith("## "):
            h = doc.add_heading(level=1)
            add_runs(h, stripped[3:])
        elif stripped.startswith("# "):
            h = doc.add_heading(level=1)
            add_runs(h, stripped[2:])
        elif stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            add_table(doc, rows)
            continue
        elif stripped.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, stripped[2:])
        elif stripped.startswith("> "):
            add_paragraph(doc, stripped[2:])
        else:
            add_paragraph(doc, stripped)
        i += 1

    doc.save(OUT)
    print(f"Generado: {OUT}")


if __name__ == "__main__":
    main()
