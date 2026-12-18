"""Export karet do Word dokumentu (.docx): tabulka s pevnými rozměry, každá karta = PNG přesné velikosti."""
from __future__ import annotations

import io
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt

from .layout import Placement, Settings
from .pdf import CARD_GAP_MM, PAGE_MARGIN_MM, PAGES, grid_for
from .render import render_card_png

PAGE_MM = {"A4": (210.0, 297.0), "Letter": (215.9, 279.4)}


def render_docx(layouts: list[list[Placement]], images: dict[int, Path], s: Settings,
                page: str = "A4", cut_line: bool = True, dpi: int = 300) -> bytes:
    d = s.card_diameter_mm
    cols, rows_per_page = grid_for(page, d)
    if cols < 1 or rows_per_page < 1:
        raise ValueError(f"Karta Ø {d} mm se nevejde na {page}")
    pw, ph = PAGE_MM[page]
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(pw), Mm(ph)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Mm(PAGE_MARGIN_MM))
    sec.header_distance = sec.footer_distance = Mm(2)
    # výchozí odstavec bez mezer
    st = doc.styles["Normal"]
    st.paragraph_format.space_before = st.paragraph_format.space_after = Pt(0)
    st.font.size = Pt(1)

    cell_w = d + CARD_GAP_MM
    n_rows = -(-len(layouts) // cols)
    table = doc.add_table(rows=n_rows, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    mar = OxmlElement("w:tblCellMar")  # nulové vnitřní okraje buněk
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), "0")
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tblPr.append(mar)
    for col in table.columns:
        col.width = Mm(cell_w)
    for r in table.rows:
        r.height = Mm(cell_w)
        r.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        trPr = r._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))

    for n, pl in enumerate(layouts):
        cell = table.cell(n // cols, n % cols)
        cell.width = Mm(cell_w)
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.line_spacing = 1.0
        buf = io.BytesIO()
        render_card_png(pl, images, s, dpi, cut_line).save(buf, "PNG", dpi=(dpi, dpi))
        buf.seek(0)
        par.add_run().add_picture(buf, width=Mm(d), height=Mm(d))
    doc.core_properties.title = "Dobble karty"
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
