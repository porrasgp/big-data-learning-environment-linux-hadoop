#!/usr/bin/env python3
"""Generate readable PDFs from each project's MANUAL_EJECUCION.md.

The Markdown files remain the source of truth. This intentionally supports the
small Markdown subset used by the project manuals: headings, paragraphs,
lists, fenced code, blockquotes and tables.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
DEFAULT_MANUALS = sorted(ROOT.glob("*/MANUAL_EJECUCION.md"))


def inline(text: str) -> str:
    """Convert common inline Markdown to safe ReportLab markup."""
    text = escape(text, {"\"": "&quot;"})
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r'<link href="\2" color="#0E7490">\1</link>', text)
    return text


def make_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "ManualTitle", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=22, leading=27, textColor=colors.HexColor("#102A43"),
            spaceAfter=12,
        ),
        "h2": ParagraphStyle(
            "ManualH2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=15, leading=19, textColor=colors.HexColor("#0E7490"),
            spaceBefore=12, spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "ManualH3", parent=base["Heading3"], fontName="Helvetica-Bold",
            fontSize=11.5, leading=15, textColor=colors.HexColor("#243B53"),
            spaceBefore=8, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "ManualBody", parent=base["BodyText"], fontName="Helvetica",
            fontSize=9.5, leading=13.5, textColor=colors.HexColor("#243B53"),
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "ManualBullet", parent=base["BodyText"], fontName="Helvetica",
            fontSize=9.3, leading=13, leftIndent=14, firstLineIndent=-8,
            textColor=colors.HexColor("#243B53"), spaceAfter=3,
        ),
        "quote": ParagraphStyle(
            "ManualQuote", parent=base["BodyText"], fontName="Helvetica-Oblique",
            fontSize=9.2, leading=13, leftIndent=14, textColor=colors.HexColor("#627D98"),
            spaceAfter=6,
        ),
        "code": ParagraphStyle(
            "ManualCode", fontName="Courier", fontSize=7.6, leading=10,
            textColor=colors.HexColor("#102A43"),
        ),
        "table_head": ParagraphStyle(
            "ManualTableHead", fontName="Helvetica-Bold", fontSize=7.8,
            leading=10, textColor=colors.white,
        ),
        "table_cell": ParagraphStyle(
            "ManualTableCell", fontName="Helvetica", fontSize=7.6,
            leading=9.5, textColor=colors.HexColor("#243B53"),
        ),
    }


def table_rows(lines: list[str], styles):
    rows = []
    for index, line in enumerate(lines):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if index == 1 and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        style = styles["table_head"] if index == 0 else styles["table_cell"]
        rows.append([Paragraph(inline(cell), style) for cell in cells])
    if not rows:
        return None
    width = (A4[0] - 4 * cm) / len(rows[0])
    table = Table(rows, colWidths=[width] * len(rows[0]), repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102A43")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F0F4F8")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#BCCCDC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def code_block(text: str, styles):
    """Draw a code block with a visible light box and dark text."""
    block = Table(
        [[Preformatted(text, styles["code"])]],
        colWidths=[A4[0] - 4 * cm],
        hAlign="LEFT",
    )
    block.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F0F4F8")),
        ("BOX", (0, 0), (-1, -1), 0.35, colors.HexColor("#BCCCDC")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return block


def markdown_story(source: Path, styles):
    lines = source.read_text(encoding="utf-8").splitlines()
    story = []
    paragraph = []
    code = []
    table = []
    in_code = False

    def flush_paragraph():
        if paragraph:
            story.append(Paragraph(inline(" ".join(paragraph)), styles["body"]))
            paragraph.clear()

    def flush_table():
        if table:
            flush_paragraph()
            rendered = table_rows(table, styles)
            if rendered:
                story.extend([Spacer(1, 3), rendered, Spacer(1, 7)])
            table.clear()

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("```"):
            flush_paragraph()
            flush_table()
            if in_code:
                story.append(code_block("\n".join(code), styles))
                code.clear()
            in_code = not in_code
            continue
        if in_code:
            code.append(line)
            continue
        if line.startswith("|") and line.endswith("|"):
            flush_paragraph()
            table.append(line)
            continue
        flush_table()
        if not line.strip():
            flush_paragraph()
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            style = styles["title"] if level == 1 else styles["h2"] if level == 2 else styles["h3"]
            story.append(Paragraph(inline(heading.group(2)), style))
            continue
        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        if bullet:
            flush_paragraph()
            story.append(Paragraph("• " + inline(bullet.group(1)), styles["bullet"]))
            continue
        numbered = re.match(r"^\s*(\d+)\.\s+(.+)$", line)
        if numbered:
            flush_paragraph()
            story.append(Paragraph(f"{numbered.group(1)}. {inline(numbered.group(2))}", styles["bullet"]))
            continue
        if line.startswith(">"):
            flush_paragraph()
            story.append(Paragraph(inline(line[1:].strip()), styles["quote"]))
            continue
        paragraph.append(line.strip())
    flush_paragraph()
    flush_table()
    return story


def generate(source: Path) -> Path:
    output = source.with_name("MANUAL_EJECUCION.pdf")
    styles = make_styles()
    doc = BaseDocTemplate(
        str(output), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.7 * cm, bottomMargin=1.7 * cm,
        title=source.stem,
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")

    def footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D9E2EC"))
        canvas.line(document.leftMargin, 1.15 * cm, A4[0] - document.rightMargin, 1.15 * cm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#627D98"))
        canvas.drawString(document.leftMargin, 0.75 * cm, source.parent.name)
        canvas.drawRightString(A4[0] - document.rightMargin, 0.75 * cm, f"Página {document.page}")
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="manual", frames=[frame], onPage=footer)])
    doc.build(markdown_story(source, styles))
    print(f"Generado: {output}")
    return output


def main():
    manuals = [ROOT / argument for argument in sys.argv[1:]] or DEFAULT_MANUALS
    missing = [path for path in manuals if not path.is_file()]
    if missing:
        raise SystemExit("No existe: " + ", ".join(str(path) for path in missing))
    for manual in manuals:
        generate(manual)


if __name__ == "__main__":
    main()
