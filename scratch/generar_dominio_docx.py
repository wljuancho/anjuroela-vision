"""Genera Dominio_del_Negocio_Angel_Vision_v1.0.docx a partir del Markdown canónico.

Convierte de forma genérica el documento Dominio_del_Negocio_Angel_Vision_v1.0.md
(títulos, tablas, listas, bloques de código, negritas y código en línea) a DOCX,
siguiendo el estilo de los demás entregables de documentacion/.
"""

import os
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(BASE, "..", "documentacion", "Dominio_del_Negocio_Angel_Vision_v1.0.md")
OUT_PATH = os.path.join(BASE, "..", "documentacion", "Dominio_del_Negocio_Angel_Vision_v1.0.docx")

ACCENT = RGBColor(0x1F, 0x4E, 0x79)
CODE_BG = "F2F2F2"
HEAD_BG = "1F4E79"

TOKEN_RE = re.compile(r"(\*\*.*?\*\*|`.*?`)", re.DOTALL)


def add_markdown_runs(paragraph, text):
    for token in TOKEN_RE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        else:
            paragraph.add_run(token)


def shade_paragraph(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def add_table(doc, rows):
    header = rows[0]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, cell in enumerate(table.rows[0].cells):
        shade_cell(cell, HEAD_BG)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(header[i])
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(9)
    for row in rows[1:]:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            if i >= len(cells):
                break
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            add_markdown_runs(p, value)
            for run in p.runs:
                if run.font.size is None:
                    run.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_code_block(doc, lines):
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        shade_paragraph(p, CODE_BG)
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def split_table_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_table_separator(cells):
    return all(re.fullmatch(r":?-{2,}:?", c) for c in cells)


def build_document():
    with open(MD_PATH, encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(6)

    for level in ("Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[level]
        style.font.color.rgb = ACCENT
        style.font.name = "Calibri"
        style.font.bold = True
    doc.styles["Heading 1"].font.size = Pt(15)
    doc.styles["Heading 2"].font.size = Pt(12.5)
    doc.styles["Heading 3"].font.size = Pt(11.5)

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            i += 1
            continue

        fence = re.fullmatch(r"```(\w*)", stripped)
        if fence:
            block = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, block)
            continue

        if stripped.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = split_table_row(lines[i])
                if not is_table_separator(cells):
                    rows.append(cells)
                i += 1
            if rows:
                add_table(doc, rows)
            continue

        if stripped.startswith("#### "):
            doc.add_heading(stripped[5:].strip(), level=3)
            i += 1
            continue
        if stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=2)
            i += 1
            continue
        if stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=1)
            i += 1
            continue
        if stripped.startswith("# "):
            title = doc.add_heading(stripped[2:].strip(), level=0)
            title.alignment = 1
            title.runs[0].font.color.rgb = ACCENT
            i += 1
            continue

        if stripped.startswith("> "):
            p = doc.add_paragraph()
            run = p.add_run(stripped[2:].strip())
            run.italic = True
            i += 1
            continue

        if stripped.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            add_markdown_runs(p, stripped[2:].strip())
            i += 1
            continue

        num = re.match(r"(\d+)\.\s+(.*)", stripped)
        if num:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(18)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(f"{num.group(1)}. ")
            run.bold = True
            add_markdown_runs(p, num.group(2))
            i += 1
            continue

        p = doc.add_paragraph()
        add_markdown_runs(p, stripped)
        i += 1

    doc.save(OUT_PATH)
    print(f"Generated: {os.path.normpath(OUT_PATH)}")


if __name__ == "__main__":
    build_document()
