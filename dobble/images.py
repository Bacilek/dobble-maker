"""Příprava obrázků: ořez průhlednosti, čtverec, kruhová maska u neprůhledných."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from PIL.PngImagePlugin import PngInfo

MAX_PX = 700  # ≈ 210 DPI pro symbol 85 mm; pro karty ~83 mm s 8 symboly bohatě stačí (>300 DPI)


def prepare_symbol(src: Path, dst: Path) -> None:
    save_symbol(process(Image.open(src)), dst)


def process(im: Image.Image) -> Image.Image:
    """Ořez průhlednosti → čtverec; neprůhledné obrázky do kruhu; zmenšení na MAX_PX."""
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
    return im


def content_ratio(im: Image.Image) -> float:
    """Poměr (nejvzdálenější neprůhledný bod od středu) / (půlka strany).

    1.0 = obsah se vejde do vepsané kružnice, ~1.41 = obsah vyplňuje rohy čtverce.
    Obrázek se pak kreslí ve straně `průměr / ratio`, takže po libovolném natočení
    nikdy nepřesáhne kružnici vyhrazenou pro symbol.
    """
    n = 96
    a = im.getchannel("A").resize((n, n), Image.BOX)
    px = a.load()
    c = (n - 1) / 2
    far = 0.0
    for y in range(n):
        for x in range(n):
            if px[x, y] > 40:
                far = max(far, ((x - c) ** 2 + (y - c) ** 2) ** 0.5 + 0.7)  # +0.7 px = konzervativně
    return min(max(far / (n / 2), 0.35), 1.42)


def save_symbol(im: Image.Image, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    meta = PngInfo()
    meta.add_text("dobble_ratio", f"{content_ratio(im):.4f}")
    im.save(dst, "PNG", optimize=True, pnginfo=meta)


_ratio_cache: dict[str, float] = {}


def symbol_ratio(path: Path) -> float:
    key = str(path)
    if key not in _ratio_cache:
        with Image.open(path) as im:
            _ratio_cache[key] = float(im.info.get("dobble_ratio", 1.0))
    return _ratio_cache[key]
