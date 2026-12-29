"""Native Word layout for the bundled resume.html template."""

import re
import sys
from unicodedata import east_asian_width
from io import BytesIO

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor


LATIN_FONT, CJK_FONT = {
    "darwin": ("Arial", "Heiti SC"),
    "win32": ("Arial", "Microsoft YaHei"),
}.get(sys.platform, ("Liberation Sans", "Noto Sans CJK SC"))


def write(p, text, size=10.5, bold=False, color="172333", italic=False):
    if not text:
        return
    run = p.add_run(re.sub(r"[ \r\n]+", " ", text))
    run.font.name = LATIN_FONT
    run._r.rPr.rFonts.set(qn("w:eastAsia"), CJK_FONT)
    run.font.size = Pt(size)
    run.bold, run.italic = bold, italic
    run.font.color.rgb = RGBColor.from_string(color)
    return run


def inline(p, node, size=10.5, bold=False, italic=False):
    write(p, node.text, size, bold, italic=italic)
    for sub in node:
        if sub.tag == "a":
            link = OxmlElement("w:hyperlink")
            rel = p.part.relate_to(sub.get("href"), RT.HYPERLINK, is_external=True)
            link.set(qn("r:id"), rel)
            run = write(p, sub.text_content(), size, bold, "233D62", italic)
            run.underline = True
            link.append(run._r)
            p._p.append(link)
        elif sub.tag == "br":
            p.add_run().add_break()
        elif isinstance(sub.tag, str):
            inline(p, sub, size, bold or sub.tag in ("strong", "b"), italic or sub.tag == "em")
        write(p, sub.tail, size, bold, italic=italic)


def masthead(doc, header, portrait, content_width):
    box = doc
    if portrait:
        table = doc.add_table(rows=1, cols=2)
        table.autofit = False
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for col, cell, width in zip(
            table.columns, table.rows[0].cells, (content_width - Mm(24), Mm(24))
        ):
            col.width = cell.width = width
            margins = OxmlElement("w:tcMar")
            for side in ("left", "top", "right", "bottom"):
                edge = OxmlElement("w:" + side)
                edge.set(qn("w:w"), "0")
                edge.set(qn("w:type"), "dxa")
                margins.append(edge)
            cell._tc.get_or_add_tcPr().append(margins)
        box, photo = table.rows[0].cells
        p = photo.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.add_run().add_picture(BytesIO(portrait), width=Mm(20))
    name = header.find(".//h1").text_content().strip()
    p = box.paragraphs[0] if portrait else box.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    write(p, name, 25, True)
    contacts = header.findall('.//ul[@class="contacts"]/li')
    if contacts:
        p = box.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        for i, item in enumerate(contacts):
            if i:
                write(p, " | ", 9.5)
            inline(p, item, 9.5)
    summary = header.find('.//p[@class="lede"]')
    if summary is not None and summary.text_content().strip():
        p = box.add_paragraph()
        inline(p, summary)
        p.paragraph_format.space_after = Pt(3)
    title = header.getroottree().findtext("head/title") or ""
    doc.core_properties.author = name
    doc.core_properties.title = title.strip() or name
    doc.core_properties.comments = ""


def article(doc, node, content_width):
    p = doc.add_paragraph()
    fmt = p.paragraph_format
    fmt.keep_with_next = True
    fmt.space_before = Pt(3)
    fmt.tab_stops.add_tab_stop(content_width, WD_TAB_ALIGNMENT.RIGHT)
    inline(p, node.find("./div/h3"), bold=True)
    date = node.find('./div/*[@class="item-date"]')
    if date is not None:
        write(p, "\t" + date.text_content(), 9.5, color="4D5B6B")
    # Some versions put the paper title before the bullets, others after.
    for part in node.xpath('./p[@class="item-sub"] | ./ul[@class="bullets"]/li'):
        if part.tag == "li":
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.left_indent = Pt(12)
            p.paragraph_format.first_line_indent = Pt(-7)
            inline(p, part)
        else:
            inline(doc.add_paragraph(), part, 10 if part.find("em") is not None else 10.5)


def skill_column(section):
    # Estimate a common tab stop. For lengthy labels keep the whole list inline
    # so a long label cannot advance to an unrelated default tab stop.
    width = 62
    for label in section.xpath('./dl[@class="skills"]/div[@class="skill"]/dt'):
        size = sum(
            11 if east_asian_width(c) in ("W", "F") or c in "MWmw" else 8 if c.isupper() else 7
            for c in label.text_content().strip()
        )
        width = max(width, size + 9)
    return Pt(width) if width <= 156 else None


def build_word(main, portrait, path, spacing, size_mm=(210, 297)):
    doc = Document()
    page = doc.sections[0]
    page.page_width, page.page_height = map(Mm, size_mm)
    page.top_margin = page.bottom_margin = Mm(14)
    page.left_margin = page.right_margin = Mm(16)
    for name in ("Normal", "List Bullet", "Heading 1"):
        style = doc.styles[name]
        style.font.name = LATIN_FONT
        style.font.size = Pt(10.5)
        style.paragraph_format.line_spacing = spacing
        style.paragraph_format.space_after = Pt(0.5)
    content_width = page.page_width - page.left_margin - page.right_margin
    masthead(doc, main.find("header"), portrait, content_width)
    for section in main.findall("section"):
        p = doc.add_paragraph(style="Heading 1")
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(2)
        write(p, section.find(".//h2").text_content(), 11.5, True, "1D4262")
        column = skill_column(section)
        for node in section.xpath(
            './article | ./div[@class="stream"]/article | ./dl[@class="skills"]/div[@class="skill"]'
        ):
            if node.tag == "article":
                article(doc, node, content_width)
            else:
                p = doc.add_paragraph()
                if column is not None:
                    p.paragraph_format.left_indent = column
                    p.paragraph_format.first_line_indent = -column
                    p.paragraph_format.tab_stops.add_tab_stop(column)
                inline(p, node.find("dt"), bold=True)
                write(p, "\t" if column is not None else "\u2003")
                inline(p, node.find("dd"))
    doc.save(path)
