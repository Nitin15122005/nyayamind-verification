#!/usr/bin/env python3
"""Build double-anonymous Word submission files from the Markdown source.

The CI workflow installs python-docx and Pillow, embeds the canonical project figures,
and uploads the anonymous manuscript and separate title page as a review artifact.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


INLINE = re.compile(r"(\*\*.*?\*\*|\*.*?\*|`.*?`)")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


def set_run_font(run, name="Times New Roman", size=10, bold=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_inline(paragraph, text):
    pos = 0
    for match in INLINE.finditer(text):
        if match.start() > pos:
            run = paragraph.add_run(text[pos:match.start()])
            set_run_font(run)
        token = match.group(0)
        if token.startswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, bold=True)
        elif token.startswith("*"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, italic=True)
        else:
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, name="Consolas", size=9)
        pos = match.end()
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)
    set_run_font(run, size=9)


def configure_document(doc, title):
    sec = doc.sections[0]
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    sec.left_margin = Inches(1)
    sec.right_margin = Inches(1)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(10)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for name, size in (("Title", 16), ("Heading 1", 13), ("Heading 2", 11), ("Heading 3", 10)):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.keep_with_next = True
    doc.core_properties.title = title
    doc.core_properties.subject = "Double-anonymous research manuscript"
    add_page_number(sec.footer.paragraphs[0])


def parse_table(lines, doc):
    parsed = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", x or "-") for x in cells):
            continue
        parsed.append(cells)
    if not parsed:
        return
    ncols = max(len(row) for row in parsed)
    table = doc.add_table(rows=0, cols=ncols)
    table.style = "Table Grid"
    for ridx, row in enumerate(parsed):
        cells = table.add_row().cells
        for cidx in range(ncols):
            value = row[cidx] if cidx < len(row) else ""
            p = cells[cidx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, value)
            if ridx == 0:
                for run in p.runs:
                    run.bold = True
                    run.font.size = Pt(9)
            else:
                for run in p.runs:
                    run.font.size = Pt(9)
    doc.add_paragraph()


def build_docx(markdown_path: Path, output_path: Path, *, title_page=False):
    text = markdown_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = "Submission title page" if title_page else "Statutory-Identity-Aware Verification of AI-Generated Indian Legal Summaries"
    doc = Document()
    configure_document(doc, title)
    i = 0
    in_references = False
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line == "---":
            i += 1
            continue
        heading = HEADING.match(line)
        if heading:
            level = min(len(heading.group(1)), 3)
            heading_text = heading.group(2).strip()
            if heading_text.casefold() == "references":
                in_references = True
            if level == 1 and not title_page:
                p = doc.add_paragraph(style="Title")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline(p, heading_text)
            else:
                p = doc.add_heading("", level=level)
                p.paragraph_format.keep_with_next = True
                add_inline(p, heading_text)
            i += 1
            continue
        image_match = IMAGE.match(line)
        if image_match:
            alt, relpath = image_match.groups()
            image_path = (markdown_path.parent / relpath).resolve()
            if not image_path.is_file():
                raise FileNotFoundError(f"Figure not found: {image_path}")
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            run = p.add_run()
            picture = run.add_picture(str(image_path), width=Inches(6.0))
            picture._inline.docPr.set("descr", alt)
            i += 1
            continue
        if line.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            parse_table(table_lines, doc)
            continue
        if line.startswith("- ") or re.match(r"\d+\.\s+", line):
            if in_references:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.first_line_indent = Inches(-0.25)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(4)
                add_inline(p, re.sub(r"^(?:-\s+|\d+\.\s+)", "", line))
            else:
                style = "List Bullet" if line.startswith("- ") else "List Number"
                p = doc.add_paragraph(style=style)
                p.paragraph_format.line_spacing = 1.15
                add_inline(p, re.sub(r"^(?:-\s+|\d+\.\s+)", "", line))
            i += 1
            continue
        # Join wrapped Markdown source lines into a single Word paragraph.
        parts = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt == "---" or HEADING.match(nxt) or IMAGE.match(nxt) or nxt.startswith("|") or nxt.startswith("- ") or re.match(r"\d+\.\s+", nxt):
                break
            parts.append(nxt)
            i += 1
        paragraph_text = " ".join(parts)
        p = doc.add_paragraph()
        if paragraph_text.startswith("**Fig. "):
            p.style = doc.styles["Caption"]
            p.paragraph_format.keep_with_next = False
        add_inline(p, paragraph_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manuscript", type=Path, default=Path("research/paper/NYAYAMIND_PHASE3_PRIMARY_MANUSCRIPT.md"))
    parser.add_argument("--title-page", type=Path, default=Path("research/paper/NYAYAMIND_PHASE3_TITLE_PAGE.md"))
    parser.add_argument("--output-dir", type=Path, default=Path("dist/submission"))
    args = parser.parse_args()
    build_docx(args.manuscript, args.output_dir / "anonymous_manuscript.docx")
    build_docx(args.title_page, args.output_dir / "title_page.docx", title_page=True)
    print(f"Built {args.output_dir / 'anonymous_manuscript.docx'}")
    print(f"Built {args.output_dir / 'title_page.docx'}")


if __name__ == "__main__":
    main()
