"""Testovací sady: syntetické očíslované symboly + definice porovnávacích balíčků."""
from __future__ import annotations

import colorsys
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .engine import build_deck, expected_cards_after_removal, full_size, make_deck, report

SIZE = 360


def _polygon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n))
            for i in range(n)]


def make_symbol(i: int, dst: Path) -> None:
    """Symbol č. i: tvar (7 druhů) × barva (zlatý řez), s velkým číslem uprostřed."""
    hue = (i * 0.61803398875) % 1.0
    fill = tuple(int(255 * c) for c in colorsys.hsv_to_rgb(hue, 0.65, 0.88))
    dark = tuple(int(255 * c) for c in colorsys.hsv_to_rgb(hue, 0.75, 0.45))
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = SIZE / 2, SIZE / 2 - 8
    shape = i % 7
    kw = dict(fill=fill, outline=dark, width=8)
    if shape == 0:
        d.ellipse((c - r, c - r, c + r, c + r), **kw)
    elif shape == 1:
        d.rounded_rectangle((c - r * .85, c - r * .85, c + r * .85, c + r * .85), radius=24, **kw)
    elif shape == 2:
        d.polygon(_polygon(c, c + r * .12, r, 3, -math.pi / 2), **kw)
    elif shape == 3:
        d.polygon(_polygon(c, c, r, 4, 0), **kw)
    elif shape == 4:
        d.polygon(_polygon(c, c, r, 6, 0), **kw)
    elif shape == 5:
        pts = []
        for k in range(10):
            rr = r if k % 2 == 0 else r * .5
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
        d.polygon(pts, **kw)
    else:
        t = r * .36
        d.polygon([(c - t, c - r), (c + t, c - r), (c + t, c - t), (c + r, c - t), (c + r, c + t),
                   (c + t, c + t), (c + t, c + r), (c - t, c + r), (c - t, c + t), (c - r, c + t),
                   (c - r, c - t), (c - t, c - t)], **kw)
    try:
        font = ImageFont.load_default(size=130)
    except TypeError:
        font = ImageFont.load_default()
    d.text((c, c), str(i + 1), font=font, fill=(255, 255, 255, 255), anchor="mm",
           stroke_width=8, stroke_fill=dark)
    from .images import save_symbol
    save_symbol(im, dst)


def sample_symbols(n: int, cache: Path) -> list[Path]:
    paths = []
    for i in range(n):
        p = cache / f"s{i}.png"
        if not p.exists():
            make_symbol(i, p)
        paths.append(p)
    return paths


# id, titulek, řád, počet různých obrázků, počet karet (None = všechny)
SAMPLES = [
    ("orig55", "Jako originál: 57 různých obrázků, 55 karet", 7, 57, 55),
    ("plna57", "Plná rovina: 57 různých obrázků, 57 karet", 7, 57, None),
    ("minus1", "O 1 méně: 56 různých obrázků", 7, 56, None),
    ("plus1_ord7", "O 1 víc: 58 obrázků, řád 7 (1 obrázek zbyde)", 7, 58, None),
    ("plus1_ord8", "O 1 víc: 58 obrázků skutečně využito (řád 8)", 8, 58, None),
]


def sample_info(sample_id: str) -> dict:
    for sid, title, order, m, cards in SAMPLES:
        if sid == sample_id:
            return {"id": sid, "title": title, "order": order, "images": m, "cards": cards}
    raise KeyError(sample_id)


def explain(sid: str) -> dict:
    """Statistiky + ověření + nezávislý výpočet očekávaného počtu karet."""
    info = sample_info(sid)
    order, m, n_cards = info["order"], info["images"], info["cards"]
    deck = make_deck(order, m, n_cards)
    rep = report(deck)
    total = full_size(order)
    k = order + 1
    notes = []
    if m >= total and n_cards is None:
        expected = total
        notes.append(f"{order}² + {order} + 1 = {order*order} + {order} + 1 = {total} karet, {k} symbolů na kartě")
        if m > total:
            notes.append(f"Nahráno {m} obrázků, rovina jich využije {total}; {m - total} zbyde nevyužito.")
    elif n_cards is not None:
        expected = n_cards
        notes.append(f"Plná rovina má {total} karet; zkráceno na {n_cards} (odebráno {total - n_cards}).")
        notes.append("Odebrání karet nemůže porušit pravidlo „právě 1 společný symbol“.")
    else:
        # nezávislý výpočet: přímky plné roviny, které neprochází žádným odebraným bodem
        removed = set(deck.removed)
        expected = expected_cards_after_removal(order, removed)
        notes.append(f"Plná rovina: {total} karet a {total} symbolů. Odebráno {len(removed)} symbolů "
                     f"(a všechny karty, které je obsahují): zbývá {expected} karet.")
        notes.append("Symbol nelze jen vymazat z karet: dvojice karet, které se protínaly jen v něm, "
                     "by neměla společný symbol.")
    rep["expected_cards"] = expected
    rep["cards_match_expected"] = rep["cards"] == expected
    rep["notes"] = notes
    rep["order"] = order
    rep["images_requested"] = m
    rep["images_unused"] = max(0, m - rep["distinct_images"])
    rep["title"] = info["title"]
    rep["id"] = sid
    return rep
