#!/usr/bin/env python3
"""Build double-anonymous Word submission files from the Markdown source.

The CI workflow installs python-docx and Pillow, embeds the canonical project figures,
and uploads the anonymous manuscript and separate title page as a review artifact.
"""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


INLINE = re.compile(r"(\*\*.*?\*\*|\*.*?\*|`.*?`)")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
# Markdown backslash escapes (e.g. \*) are swapped for private-use characters before
# inline parsing, so they are not read as emphasis, and restored as the literal character.
ESCAPABLE = "\\`*_{}[]()#+-.!|"
ESCAPE = re.compile(r"\\([" + re.escape(ESCAPABLE) + r"])")
TO_PLACEHOLDER = {ch: chr(0xE000 + i) for i, ch in enumerate(ESCAPABLE)}
FROM_PLACEHOLDER = str.maketrans({v: k for k, v in TO_PLACEHOLDER.items()})


def set_run_font(run, name="Times New Roman", size=10, bold=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_inline(paragraph, text):
    text = ESCAPE.sub(lambda m: TO_PLACEHOLDER[m.group(1)], text)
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
    for run in paragraph.runs:
        run.text = run.text.translate(FROM_PLACEHOLDER)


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
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.keep_with_next = True
    caption = doc.styles["Caption"]
    caption.font.name = "Times New Roman"
    caption._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    caption.font.size = Pt(9)
    caption.font.bold = False
    caption.font.color.rgb = RGBColor(0, 0, 0)
    doc.core_properties.title = title
    doc.core_properties.subject = "Double-anonymous research manuscript"
    # Avoid leaking the build account or repository identity through Office metadata.
    for field in ("author", "last_modified_by", "comments", "keywords", "category", "identifier", "language"):
        setattr(doc.core_properties, field, "")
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


def draw_pipeline_figure(output_path: Path) -> Path:
    """Create a simplified, legible, anonymized pipeline diagram for the manuscript."""
    width, height = 2400, 1400
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    regular_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try:
        heading_font = ImageFont.truetype(bold_path, 42)
        body_font = ImageFont.truetype(regular_path, 34)
        final_heading_font = ImageFont.truetype(bold_path, 52)
        final_body_font = ImageFont.truetype(regular_path, 36)
    except OSError:
        heading_font = body_font = final_heading_font = final_body_font = ImageFont.load_default()

    def wrap(text, font, max_width):
        words = text.split()
        lines, current = [], ""
        for word in words:
            trial = word if not current else current + " " + word
            if draw.textbbox((0, 0), trial, font=font)[2] <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def box(x, y, w, h, number, heading, body):
        draw.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=(246, 248, 250), outline=(45, 55, 65), width=5)
        title = f"{number}  {heading}"
        title_lines = wrap(title, heading_font, w - 50)
        body_lines = wrap(body, body_font, w - 60)
        y0 = y + 22
        for line in title_lines:
            bb = draw.textbbox((0, 0), line, font=heading_font)
            tw = bb[2] - bb[0]
            draw.text((x + (w - tw) / 2, y0), line, fill=(20, 35, 50), font=heading_font)
            y0 += 50
        y0 += 12
        line_h = 42
        for line in body_lines:
            bb = draw.textbbox((0, 0), line, font=body_font)
            tw = bb[2] - bb[0]
            draw.text((x + (w - tw) / 2, y0), line, fill=(35, 45, 55), font=body_font)
            y0 += line_h

    def arrow(points, direction):
        draw.line(points, fill=(35, 45, 55), width=7, joint="curve")
        x, y = points[-1]
        if direction == "right":
            tri = [(x, y), (x - 28, y - 18), (x - 28, y + 18)]
        elif direction == "left":
            tri = [(x, y), (x + 28, y - 18), (x + 28, y + 18)]
        elif direction == "down":
            tri = [(x, y), (x - 18, y - 28), (x + 18, y - 28)]
        else:
            tri = [(x, y), (x - 18, y + 28), (x + 18, y + 28)]
        draw.polygon(tri, fill=(35, 45, 55))

    bw, bh, gap = 500, 280, 80
    top_x = [80, 660, 1240, 1820]
    top_y = 100
    top = [
        ("[1]", "Generation", "Generate a legal-summary draft from the case material"),
        ("[2]", "Claim parsing", "Extract citation-bearing statements and typed references"),
        ("[3]", "Evidence retrieval", "Match Act, provision type and identifier; retrieve text"),
        ("[4]", "NLI verification", "Compare each claim with bare or identity-labelled statutory text"),
    ]
    for x, item in zip(top_x, top):
        box(x, top_y, bw, bh, *item)

    cy = top_y + bh // 2
    arrow([(top_x[0] + bw, cy), (top_x[1] - 20, cy)], "right")
    arrow([(top_x[1] + bw, cy), (top_x[2] - 20, cy)], "right")
    arrow([(top_x[2] + bw, cy), (top_x[3] - 20, cy)], "right")

    bottom_y = 610
    # Serpentine flow: after NLI, only eligible flagged claims enter the correction path.
    bottom = [
        (1820, "[5]", "Selective correction", "Rewrite only the first eligible flagged claim"),
        (1240, "[6]", "Scope gate", "Reject unauthorized changes or edits outside the target span"),
        (660, "[6b]", "Sibling regression", "Check neighboring claims, citations and ordinal integrity"),
        (80, "[7]", "Narrow re-verification", "Accept a replacement only when the new claim is ENTAILED"),
    ]
    for x, number, heading, body in bottom:
        box(x, bottom_y, bw, bh, number, heading, body)

    arrow([(top_x[3] + bw // 2, top_y + bh), (top_x[3] + bw // 2, bottom_y - 24)], "down")
    by = bottom_y + bh // 2
    arrow([(1880, by), (1800, by)], "left")
    arrow([(1280, by), (1200, by)], "left")
    arrow([(680, by), (600, by)], "left")

    # Route a validated edit to final assembly; all rejected/unchanged paths preserve original text.
    final_x, final_y, final_w, final_h = 600, 1080, 1200, 230
    arrow([(340, bottom_y + bh), (340, 1000), (1200, 1000), (1200, final_y - 24)], "down")
    draw.rounded_rectangle((final_x, final_y, final_x + final_w, final_y + final_h),
                           radius=24, fill=(235, 244, 237), outline=(45, 85, 55), width=5)
    title = "Final assembly"
    bb = draw.textbbox((0, 0), title, font=final_heading_font)
    draw.text((final_x + (final_w - (bb[2] - bb[0])) / 2, final_y + 30), title,
              fill=(25, 55, 35), font=final_heading_font)
    body = "Accepted corrections are retained; failed, unsupported or ineligible edits leave the original text unchanged"
    body_lines = wrap(body, final_body_font, final_w - 90)
    y0 = final_y + 112
    for line in body_lines:
        bb = draw.textbbox((0, 0), line, font=final_body_font)
        draw.text((final_x + (final_w - (bb[2] - bb[0])) / 2, y0), line,
                  fill=(35, 55, 40), font=final_body_font)
        y0 += 44

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, format="PNG", optimize=True)
    return output_path


def sanitize_figure(image_path: Path, output_dir: Path) -> Path:
    """Remove project-identifying labels and source-path footers for blind review."""
    image = Image.open(image_path).convert("RGB")
    width, height = image.size
    name = image_path.name
    output_names = {
        "D04_complete_pipeline.png": "Fig1.png",
        "F02_gold01_accuracy_macro_f1.png": "Fig2.png",
        "F04_gold01_confusion_matrices.png": "Fig3.png",
        "F06_evidence_coverage_209_paired.png": "Fig4.png",
    }
    output_name = output_names.get(name, name)
    if name == "D04_complete_pipeline.png":
        # Replace the dense source diagram with a larger, anonymous, legible pipeline figure.
        return draw_pipeline_figure(output_dir / output_name)
    elif name == "F02_gold01_accuracy_macro_f1.png":
        # Remove the in-image title/subtitle; the manuscript caption and methods provide context.
        image = image.crop((0, 110, width, height - 100))
    elif name == "F04_gold01_confusion_matrices.png":
        # Remove the in-image title/subtitle and replace project-branded condition labels.
        image = image.crop((0, 105, width, height - 112))
        draw = ImageDraw.Draw(image)
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        try:
            left_font = ImageFont.truetype(font_path, 27)
            right_font = ImageFont.truetype(font_path, 25)
            detail_font = ImageFont.truetype(font_path, 21)
        except OSError:
            left_font = right_font = detail_font = ImageFont.load_default()
        draw.rectangle((150, 0, 1250, 100), fill="white")
        draw.rectangle((1250, 0, width, 100), fill="white")
        draw.text((205, 5), "Bare-premise condition", fill=(90, 90, 90), font=left_font)
        draw.text((205, 53), "Correct on diagonal: 308 / 420 items", fill=(90, 90, 90), font=detail_font)
        draw.text((1350, 5), "Statutory-identity-labelled condition", fill=(35, 95, 170), font=right_font)
        draw.text((1350, 53), "Correct on diagonal: 408 / 420 items", fill=(35, 95, 170), font=detail_font)
    elif name == "F06_evidence_coverage_209_paired.png":
        # Remove the in-image title, subtitle, and panel headings; retain neutral panel markers.
        image = image.crop((0, 115, width, height - 105))
        draw = ImageDraw.Draw(image)
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        try:
            font = ImageFont.truetype(font_path, 30)
        except OSError:
            font = ImageFont.load_default()
        draw.rectangle((0, 0, width, 42), fill="white")
        draw.text((280, 4), "(a)", fill=(25, 35, 45), font=font)
        draw.text((1220, 4), "(b)", fill=(25, 35, 45), font=font)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / output_name
    image.save(output_path, format="PNG", optimize=True)
    return output_path


DEFAULT_DOC_TITLE = "Statutory-Identity-Aware Verification of AI-Generated Indian Legal Summaries"


def strip_front_matter(lines):
    """Drop a leading YAML block (--- ... ---) so it is not printed as body text."""
    if lines and lines[0].strip() == "---":
        for end in range(1, len(lines)):
            if lines[end].strip() == "---":
                return lines[end + 1:]
    return lines


def build_docx(markdown_path: Path, output_path: Path, *, title_page=False, doc_title=DEFAULT_DOC_TITLE,
               full_width_figures=False):
    """Build one .docx. Returns [(alt text, source image path)] for every embedded figure."""
    text = markdown_path.read_text(encoding="utf-8")
    lines = strip_front_matter(text.splitlines())
    title = "Submission title page" if title_page else doc_title
    doc = Document()
    configure_document(doc, title)
    section = doc.sections[0]
    figure_width = (section.page_width - section.left_margin - section.right_margin
                    if full_width_figures else Inches(6.3))
    figures = []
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
            figures.append((alt, image_path))
            image_path = sanitize_figure(image_path, output_path.parent / "figures")
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            run = p.add_run()
            picture = run.add_picture(str(image_path), width=figure_width)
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
            elif line.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.line_spacing = 1.15
                add_inline(p, line[2:])
            else:
                match = re.match(r"(\d+)\.\s+(.*)", line)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.first_line_indent = Inches(-0.25)
                p.paragraph_format.line_spacing = 1.15
                add_inline(p, f"{match.group(1)}. {match.group(2)}")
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
        if paragraph_text.startswith(("**Fig. ", "**Figure ", "**Table ")):
            p.style = doc.styles["Caption"]
            p.paragraph_format.keep_with_next = False
        add_inline(p, paragraph_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)
    return figures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manuscript", type=Path, default=Path("research/paper/NYAYAMIND_PHASE3_PRIMARY_MANUSCRIPT.md"))
    parser.add_argument("--title-page", type=Path, default=Path("research/paper/NYAYAMIND_PHASE3_TITLE_PAGE.md"))
    parser.add_argument("--output-dir", type=Path, default=Path("dist/submission"))
    parser.add_argument("--manuscript-output", default="anonymous_manuscript.docx",
                        help="File name for the manuscript .docx inside --output-dir")
    parser.add_argument("--doc-title", default=DEFAULT_DOC_TITLE,
                        help="Title stored in the .docx metadata")
    parser.add_argument("--no-title-page", action="store_true",
                        help="Skip the title page (for drafts that have none)")
    parser.add_argument("--full-width-figures", action="store_true",
                        help="Embed figures at the full text width instead of 6.3 inches")
    parser.add_argument("--figure-pdfs", action="store_true",
                        help="Copy the PDF beside each embedded 'Figure N' image to <output-dir>/FigN.pdf")
    args = parser.parse_args()
    figures = build_docx(args.manuscript, args.output_dir / args.manuscript_output, doc_title=args.doc_title,
                         full_width_figures=args.full_width_figures)
    print(f"Built {args.output_dir / args.manuscript_output} ({len(figures)} figures)")
    if args.figure_pdfs:
        for alt, image in figures:
            number = re.fullmatch(r"Figure (\d+)", alt)
            if not number:
                raise ValueError(f"Figure alt text must be 'Figure N', got {alt!r}")
            pdf = image.with_suffix(".pdf")
            if not pdf.is_file():
                raise FileNotFoundError(f"No PDF beside {image}")
            target = args.output_dir / f"Fig{number.group(1)}.pdf"
            shutil.copyfile(pdf, target)
            print(f"Copied {target.name}")
    if not args.no_title_page:
        build_docx(args.title_page, args.output_dir / "title_page.docx", title_page=True)
        print(f"Built {args.output_dir / 'title_page.docx'}")


if __name__ == "__main__":
    main()
