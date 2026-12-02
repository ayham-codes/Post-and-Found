"""Tiny markup → .docx converter used to build every written deliverable consistently.

Markup:
  # Title                → Heading 1 (chapter; starts on a new page)    ## / ### / #### → Heading 2/3/4
  - item / 1. item       → bullet / numbered paragraph ("  - " = level 2)
  ![Figure 3.1: caption](path){w=6}   → centred image, caption BELOW (style "Figure Caption")
  Table: Table 3.1: caption            → caption ABOVE, followed by a pipe table (first row = header)
  > text                 → highlighted note (used for [TO COMPLETE] placeholders)
  ``` ... ```            → monospace block
  [[PAGEBREAK]] [[TOC]] [[LOF]] [[LOT]]
  inline: **bold**, *italic*, `code`
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

FONT = "Times New Roman"
ACCENT = RGBColor(0x1F, 0x3A, 0x68)


def _field(paragraph, instr: str, placeholder: str = "Right-click → Update Field"):
    run = paragraph.add_run()
    for tag, text in (("begin", None), ("instr", instr), ("separate", None), ("text", placeholder), ("end", None)):
        if tag == "instr":
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = text; run._r.append(el)
        elif tag == "text":
            el = OxmlElement("w:t"); el.text = text; run._r.append(el)
        else:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), tag); run._r.append(el)


def _style_font(style, size, bold=False, color=None, italic=False):
    style.font.name = FONT
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    style.element.rPr.rFonts.set(qn("w:cs"), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):  # theme fonts would override FONT
        style.element.rPr.rFonts.attrib.pop(qn(a), None)
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    if color is not None:
        style.font.color.rgb = color


def new_document(header_text: str = "") -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin = Cm(3.0); sec.right_margin = Cm(2.5); sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
    st = doc.styles
    _style_font(st["Normal"], 12)
    pf = st["Normal"].paragraph_format
    pf.line_spacing = 1.5; pf.space_after = Pt(6)
    for name, size in (("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12.5), ("Heading 4", 12)):
        _style_font(st[name], size, bold=True, color=ACCENT)
        st[name].paragraph_format.keep_with_next = True
        st[name].paragraph_format.space_before = Pt(18 if name == "Heading 1" else 12)
        st[name].paragraph_format.space_after = Pt(8)
        st[name].paragraph_format.line_spacing = 1.15
    st["Heading 1"].paragraph_format.page_break_before = True
    for name in ("Figure Caption", "Table Caption"):
        s = st.add_style(name, 1); s.base_style = st["Normal"]
        _style_font(s, 10.5, bold=True)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.space_before = Pt(4); s.paragraph_format.space_after = Pt(10)
        s.paragraph_format.line_spacing = 1.0
    st["Table Caption"].paragraph_format.keep_with_next = True
    s = st.add_style("Code Block", 1); s.base_style = st["Normal"]
    _style_font(s, 9); s.font.name = "Consolas"; s.paragraph_format.line_spacing = 1.0
    s.paragraph_format.space_after = Pt(0)
    for lst in ("List Bullet", "List Bullet 2", "List Number"):
        _style_font(st[lst], 12)
        st[lst].paragraph_format.line_spacing = 1.3; st[lst].paragraph_format.space_after = Pt(3)
    # page numbers + running header
    footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER; _field(footer, "PAGE", "1")
    if header_text:
        h = sec.header.paragraphs[0]; h.text = header_text; h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for r in h.runs:
            r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x80, 0x80, 0x80); r.font.name = FONT
    # ask Word to refresh TOC/LOF/LOT on open
    upd = OxmlElement("w:updateFields"); upd.set(qn("w:val"), "true"); doc.settings.element.append(upd)
    return doc


INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)")


def add_inline(p, text: str, size=None, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(10)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1]); r.italic = True
        else:
            r = p.add_run(part)
        if bold:
            r.bold = True
        if size:
            r.font.size = Pt(size)
        if re.search(r"[؀-ۿ]", part):
            r.font.rtl = True
            r.font.name = "Arial"; r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), "Arial")


def _shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trPr.append(el)


def add_table(doc, rows: list[list[str]], font_size=9.5):
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW"); tblPr.append(tblW)
    tblW.set(qn("w:type"), "pct"); tblW.set(qn("w:w"), "5000")  # full text width
    for i, row in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.paragraphs[0].paragraph_format.line_spacing = 1.0
            cell.paragraphs[0].paragraph_format.space_after = Pt(1)
            add_inline(cell.paragraphs[0], row[j] if j < len(row) else "", size=font_size, bold=(i == 0))
            if i == 0:
                _shade(cell, "DCE3F0")
    _repeat_header(t.rows[0])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def render(doc, text: str, base: Path):
    lines = text.splitlines()
    i = 0
    para_buf: list[str] = []

    def flush():
        if para_buf:
            p = doc.add_paragraph(); p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(p, " ".join(s.strip() for s in para_buf)); para_buf.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            flush(); i += 1; continue
        if s.startswith("```"):
            flush(); i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                p = doc.add_paragraph(lines[i] or " ", style="Code Block"); i += 1
            i += 1; doc.add_paragraph(); continue
        if s == "[[PAGEBREAK]]":
            flush(); doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE); i += 1; continue
        if s in ("[[TOC]]", "[[LOF]]", "[[LOT]]"):
            flush()
            instr = {"[[TOC]]": 'TOC \\o "1-3" \\h \\z \\u', "[[LOF]]": 'TOC \\h \\z \\t "Figure Caption,1"',
                     "[[LOT]]": 'TOC \\h \\z \\t "Table Caption,1"'}[s]
            _field(doc.add_paragraph(), instr); i += 1; continue
        m = re.match(r"^(#{1,4}) (.+)$", s)
        if m:
            flush(); doc.add_heading(m.group(2).strip(), level=len(m.group(1))); i += 1; continue
        m = re.match(r"^!\[(.+?)\]\((.+?)\)(\{w=([\d.]+)\})?$", s)
        if m:
            flush()
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str((base / m.group(2)).resolve()), width=Inches(float(m.group(4) or 6.0)))
            cap = doc.add_paragraph(style="Figure Caption"); add_inline(cap, m.group(1)); i += 1; continue
        if s.startswith("Table: "):
            flush()
            cap = doc.add_paragraph(style="Table Caption"); add_inline(cap, s[7:]); i += 1
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            add_table(doc, rows); continue
        if s.startswith("> "):
            flush()
            p = doc.add_paragraph(); r = p.add_run(s[2:]); r.italic = True
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW; i += 1; continue
        m = re.match(r"^(\s*)([-*]|\d+\.) (.+)$", ln)
        if m:
            flush()
            lvl2 = len(m.group(1)) >= 2
            if m.group(2)[0].isdigit():
                p = doc.add_paragraph(style="List Number" if not lvl2 else "List Bullet 2")
                add_inline(p, m.group(3)) if not lvl2 else add_inline(p, m.group(3))
                # keep literal numbering (deterministic, survives re-ordering)
                p.style = doc.styles["List Bullet 2" if lvl2 else "Normal"]
                if not lvl2:
                    p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.6)
                    p.runs[0].text = f"{m.group(2)} " + p.runs[0].text
                    p.paragraph_format.space_after = Pt(3)
            else:
                p = doc.add_paragraph(style="List Bullet 2" if lvl2 else "List Bullet"); add_inline(p, m.group(3))
            i += 1; continue
        para_buf.append(s); i += 1
    flush()


def title_page(doc, lines: list[tuple[str, float, bool]]):
    """lines: (text, size, bold) – centred."""
    for text, size, bold in lines:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if text:
            add_inline(p, text, size=size, bold=bold)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def build(out: Path, parts: list[str], base: Path, header="", title=None):
    doc = new_document(header)
    if title:
        title_page(doc, title)
    for t in parts:
        render(doc, t, base)
    # remove the forced page break on the very first Heading 1 if it directly follows the title page
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    return out
