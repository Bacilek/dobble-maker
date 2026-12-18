"""Vygeneruje ikonu aplikace (kulatá karta se symboly) do app/static/icon.ico."""
from pathlib import Path
from PIL import Image, ImageDraw

S = 256
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((6, 6, S - 6, S - 6), fill=(255, 255, 255, 255), outline=(214, 64, 47, 255), width=10)
for (x, y, r, c) in [(95, 95, 42, (214, 64, 47)), (165, 80, 28, (43, 108, 176)),
                     (170, 160, 40, (240, 180, 40)), (90, 170, 26, (60, 160, 90))]:
    d.ellipse((x - r, y - r, x + r, y + r), fill=c + (255,))
out = Path(__file__).parent / "app" / "static" / "icon.ico"
im.save(out, sizes=[(256, 256), (64, 64), (32, 32), (16, 16)])
print("Ikona:", out)
