"""Zástupná dlaždice postavy: barevný kruh, emoji a jméno na stužce."""
from __future__ import annotations

import os
import re
import unicodedata

from PIL import Image, ImageDraw, ImageFont

from .emoji import render_emoji
from .images import process

SIZE = 700
_FONTS = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]


def slug(label: str) -> str:
    s = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "tile"


def _font(px: int) -> ImageFont.FreeTypeFont:
    for f in _FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default(size=px)


def render_tile(label: str, emoji: str, color: tuple[int, int, int]) -> Image.Image:
    ss = 2
    n = SIZE * ss
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = 6 * ss
    d.ellipse((pad, pad, n - pad, n - pad), fill=color + (255,))
    ring = 26 * ss
    d.ellipse((pad + ring, pad + ring, n - pad - ring, n - pad - ring), outline=(255, 255, 255, 255), width=8 * ss)
    em = render_emoji(emoji)
    e = int(n * 0.46)
    em = em.resize((e, e), Image.LANCZOS)
    im.alpha_composite(em, ((n - e) // 2, int(n * 0.17)))
    # jméno na bílé stužce, velikost písma se přizpůsobí šířce
    max_w = int(n * 0.70)
    px = int(n * 0.12)
    f = _font(px)
    while d.textlength(label, font=f) > max_w and px > 20:
        px -= 4
        f = _font(px)
    tw = d.textlength(label, font=f)
    cy = int(n * 0.76)
    h = int(px * 1.5)
    d.rounded_rectangle(((n - tw) / 2 - 28 * ss, cy - h / 2, (n + tw) / 2 + 28 * ss, cy + h / 2),
                        radius=h // 2, fill=(255, 255, 255, 255))
    d.text((n / 2, cy), label, font=f, fill=tuple(int(c * 0.6) for c in color) + (255,), anchor="mm")
    return process(im.resize((SIZE, SIZE), Image.LANCZOS))
