"""Vykreslení jedné karty do PNG (pro DOCX a náhledy). Používá stejné rozložení jako PDF."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from .layout import Placement, Settings

_cache: dict[str, Image.Image] = {}


def _load(path: Path) -> Image.Image:
    key = str(path)
    if key not in _cache:
        _cache[key] = Image.open(path).convert("RGBA")
    return _cache[key]


def render_card_png(pl: list[Placement], images: dict[int, Path], s: Settings, dpi: int = 300,
                    cut_line: bool = True) -> Image.Image:
    px_per_mm = dpi / 25.4
    side = round(s.card_diameter_mm * px_per_mm)
    ss = 2  # supersampling kvůli hladkému okraji kruhu
    canvas = Image.new("RGBA", (side * ss, side * ss), (255, 255, 255, 0))
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, canvas.width - 1, canvas.height - 1), fill=255)
    bg = Image.new("RGBA", canvas.size, (255, 255, 255, 255))
    canvas.paste(bg, (0, 0), mask)
    cx = cy = canvas.width / 2
    for p in pl:
        sz = max(1, round((p.draw or p.size) * px_per_mm * ss))
        im = _load(images[p.symbol]).resize((sz, sz), Image.LANCZOS)
        im = im.rotate(-p.rot, expand=True, resample=Image.BICUBIC)  # po směru hodin = jako v PDF
        x = round(cx + p.x * px_per_mm * ss - im.width / 2)
        y = round(cy + p.y * px_per_mm * ss - im.height / 2)
        canvas.alpha_composite(im, (max(x, 0), max(y, 0))) if x >= 0 and y >= 0 else canvas.paste(im, (x, y), im)
    if cut_line:
        ImageDraw.Draw(canvas).ellipse((0, 0, canvas.width - 1, canvas.height - 1),
                                       outline=(153, 153, 153, 255), width=max(1, ss))
    # ořez přesně do kruhu (symbol nikdy nepřesáhne, ale pro jistotu)
    out = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    out.paste(canvas, (0, 0), mask)
    return out.resize((side, side), Image.LANCZOS)
