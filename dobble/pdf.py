"""Sazba karet do PDF (A4 / Letter), kulaté karty v mřížce s řeznou čárou."""
from __future__ import annotations

import io
from pathlib import Path

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from .layout import Placement, Settings

PAGES = {"A4": A4, "Letter": letter}
PAGE_MARGIN_MM = 5.0
CARD_GAP_MM = 2.0


def grid_for(page: str, diameter_mm: float) -> tuple[int, int]:
    w, h = PAGES[page]
    w, h = w / mm - 2 * PAGE_MARGIN_MM, h / mm - 2 * PAGE_MARGIN_MM
    cols = int((w + CARD_GAP_MM) // (diameter_mm + CARD_GAP_MM))
    rows = int((h + CARD_GAP_MM) // (diameter_mm + CARD_GAP_MM))
    return max(cols, 0), max(rows, 0)


def render_pdf(layouts: list[list[Placement]], images: dict[int, Path], s: Settings,
               page: str = "A4", cut_line: bool = True) -> bytes:
    d = s.card_diameter_mm
    cols, rows = grid_for(page, d)
    if cols < 1 or rows < 1:
        raise ValueError(f"Karta Ø {d} mm se nevejde na {page}")
    pw, ph = PAGES[page]
    per_page = cols * rows
    grid_w = cols * d + (cols - 1) * CARD_GAP_MM
    grid_h = rows * d + (rows - 1) * CARD_GAP_MM
    x0 = (pw / mm - grid_w) / 2
    y_top = (ph / mm + grid_h) / 2

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(pw, ph))
    c.setTitle("Dobble karty")
    for n, pl in enumerate(layouts):
        if n and n % per_page == 0:
            c.showPage()
        pos = n % per_page
        col, row = pos % cols, pos // cols
        cx = x0 + d / 2 + col * (d + CARD_GAP_MM)
        cy = y_top - d / 2 - row * (d + CARD_GAP_MM)
        c.saveState()
        c.setFillColorRGB(1, 1, 1)
        if cut_line:
            c.setStrokeColorRGB(0.6, 0.6, 0.6)
            c.setLineWidth(0.3)
        c.circle(cx * mm, cy * mm, d / 2 * mm, stroke=1 if cut_line else 0, fill=1)
        for p in pl:
            c.saveState()
            c.translate((cx + p.x) * mm, (cy - p.y) * mm)  # y dolů v layoutu, nahoru v PDF
            c.rotate(-p.rot)
            half = (p.draw or p.size) / 2 * mm
            c.drawImage(str(images[p.symbol]), -half, -half, 2 * half, 2 * half,
                        mask="auto", preserveAspectRatio=True)
            c.restoreState()
        c.restoreState()
    c.save()
    return buf.getvalue()
