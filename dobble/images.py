"""Příprava obrázků: ořez průhlednosti, čtverec, kruhová maska u neprůhledných."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

MAX_PX = 700  # ≈ 210 DPI pro symbol 85 mm; pro karty ~83 mm s 8 symboly bohatě stačí (>300 DPI)


def prepare_symbol(src: Path, dst: Path) -> None:
    im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    im = im.convert("RGBA")
    if has_alpha:
        bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        side = max(im.size)
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
        im = canvas
    else:
        # neprůhledný obrázek: střed do čtverce a kruhová maska
        side = min(im.size)
        im = ImageOps.fit(im, (side, side), centering=(0.5, 0.5))
        mask = Image.new("L", (side * 2, side * 2), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, side * 2 - 1, side * 2 - 1), fill=255)
        mask = mask.resize((side, side), Image.LANCZOS)
        im.putalpha(mask)
    if im.width > MAX_PX:
        im = im.resize((MAX_PX, MAX_PX), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "PNG", optimize=True)
