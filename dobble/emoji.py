"""Emoji jako symboly: vykreslení ze systémového barevného fontu (na Windows Segoe UI Emoji)."""
from __future__ import annotations

import os
from pathlib import Path

import regex
from PIL import Image, ImageDraw, ImageFont

from .images import process, save_symbol

# (cesta k fontu, velikost; None = libovolná, jinak pevná velikost bitmapového fontu)
_FONTS = [
    ("C:/Windows/Fonts/seguiemj.ttf", 400),
    ("/System/Library/Fonts/Apple Color Emoji.ttc", 160),
    ("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109),
    ("/usr/share/fonts/noto/NotoColorEmoji.ttf", 109),
]


def _font() -> tuple[ImageFont.FreeTypeFont, int]:
    for path, size in _FONTS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size), size
    raise RuntimeError("Nenalezen barevný emoji font (Segoe UI Emoji / Apple Color Emoji / Noto Color Emoji)")


def split_emoji(text: str) -> list[str]:
    """Rozdělí text na jednotlivé emoji (včetně složených sekvencí), bez mezer, ASCII a duplicit."""
    out, seen = [], set()
    for g in regex.findall(r"\X", text):
        if g.isspace() or g.isascii() or g in seen:
            continue
        seen.add(g)
        out.append(g)
    return out


def codepoints(g: str) -> str:
    return "-".join(f"{ord(c):x}" for c in g if ord(c) != 0xFE0F)


def render_emoji(g: str) -> Image.Image:
    """Emoji → oříznutý čtvercový RGBA obrázek (stejné zpracování jako nahrané obrázky)."""
    font, size = _font()
    pad = size // 2
    im = Image.new("RGBA", (size * 2 + pad, size * 2 + pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((im.width // 2, im.height // 2), g, font=font, embedded_color=True, anchor="mm")
    if im.getchannel("A").getbbox() is None:
        raise ValueError(f"Emoji {g!r} se nepodařilo vykreslit")
    return process(im)


def save_emoji(g: str, dst: Path) -> None:
    save_symbol(render_emoji(g), dst)
