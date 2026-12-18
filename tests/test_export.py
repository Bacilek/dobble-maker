"""Ověření rozměrů ve výstupních souborech (PDF/DOCX) čtením jejich vnitřní struktury."""
import io
import zipfile
import re

import fitz
import pytest

from dobble.engine import make_deck
from dobble.layout import Settings, layout_deck, with_draw_sizes
from dobble.images import symbol_ratio, save_symbol, content_ratio
from PIL import Image
from dobble.pdf import render_pdf, grid_for
from dobble.docx_export import render_docx
from dobble.samples import sample_symbols

EMU_PER_MM = 36000


@pytest.fixture(scope="module")
def setup(tmp_path_factory):
    d = make_deck(7, 57, 55)
    paths = dict(enumerate(sample_symbols(57, tmp_path_factory.mktemp("sym"))))
    return d, paths


@pytest.mark.parametrize("diam,page,exp_grid", [(90, "A4", (2, 3)), (83, "A4", (2, 3)), (80, "A4", (2, 3)),
                                                  (60, "A4", (3, 4)), (90, "Letter", (2, 2))])
def test_grid(diam, page, exp_grid):
    assert grid_for(page, diam) == exp_grid


@pytest.mark.parametrize("diam", [83.0, 90.0])
def test_pdf_card_diameter_and_pages(setup, diam):
    deck, paths = setup
    s = Settings(card_diameter_mm=diam, seed=2)
    lay = with_draw_sizes(layout_deck(deck.cards[:12], s), lambda sym: symbol_ratio(paths[sym]))
    data = render_pdf(lay, paths, s, "A4")
    doc = fitz.open(stream=data, filetype="pdf")
    assert doc.page_count == 2  # 12 karet / 6 na stranu
    assert abs(doc[0].rect.width * 25.4 / 72 - 210) < 0.1 and abs(doc[0].rect.height * 25.4 / 72 - 297) < 0.1
    circles = [dr["rect"] for dr in doc[0].get_drawings() if dr.get("fill") and abs(dr["rect"].width - dr["rect"].height) < 0.01]
    assert len(circles) == 6
    for r in circles:
        assert abs(r.width * 25.4 / 72 - diam) < 0.05  # průměr karty v mm
        assert r.x0 * 25.4 / 72 >= 5 and r.y0 * 25.4 / 72 >= 5  # aspoň 5 mm od okraje papíru
        assert r.x1 * 25.4 / 72 <= 205 and r.y1 * 25.4 / 72 <= 292
    # 6 karet × 8 symbolů a střed každého symbolu leží uvnitř své karty
    infos = doc[0].get_image_info()
    assert len(infos) == 48
    for img in infos:
        b = fitz.Rect(img["bbox"])
        cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
        assert any(((cx - (c.x0 + c.x1) / 2) ** 2 + (cy - (c.y0 + c.y1) / 2) ** 2) ** 0.5 < c.width / 2 for c in circles)


def test_content_ratio_prevents_corner_overflow(tmp_path):
    sq = Image.new("RGBA", (200, 200), (200, 30, 30, 255))      # čtverec vyplňuje rohy
    save_symbol(sq, tmp_path / "sq.png")
    assert 1.38 < symbol_ratio(tmp_path / "sq.png") <= 1.42
    ci = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(ci).ellipse((0, 0, 199, 199), fill=(0, 0, 200, 255))
    assert 0.98 < content_ratio(ci) < 1.05
    # nejvzdálenější bod obsahu = ratio · draw / 2 = size / 2  → nepřesáhne vyhrazenou kružnici
    from dobble.layout import Placement
    pl = [[Placement(0, 0, 0, 30.0, 33.0)]]
    out = with_draw_sizes(pl, lambda s_: symbol_ratio(tmp_path / "sq.png"))[0][0]
    assert abs(symbol_ratio(tmp_path / "sq.png") * out.draw / 2 - 15.0) < 1e-6


def test_docx_picture_sizes(setup):
    deck, paths = setup
    s = Settings(card_diameter_mm=90, seed=2)
    data = render_docx(layout_deck(deck.cards[:12], s), paths, s, "A4")
    z = zipfile.ZipFile(io.BytesIO(data))
    xml = z.read("word/document.xml").decode()
    ext = re.findall(r'<wp:extent cx="(\d+)" cy="(\d+)"', xml)
    assert len(ext) == 12
    assert all(abs(int(cx) / EMU_PER_MM - 90) < 0.01 and abs(int(cy) / EMU_PER_MM - 90) < 0.01 for cx, cy in ext)
    pg = re.search(r'<w:pgSz w:w="(\d+)" w:h="(\d+)"', xml)
    assert abs(int(pg.group(1)) / 56.6929 - 210) < 0.5 and abs(int(pg.group(2)) / 56.6929 - 297) < 0.5  # twips → mm
    rows = re.findall(r'<w:trHeight w:val="(\d+)" w:hRule="exact"', xml)
    assert len(rows) == 6 and all(abs(int(r) / 56.6929 - 92) < 0.5 for r in rows)
    # 3 řádky × 92 mm = 276 mm se vejde do 297 − 2×5 mm = 287 mm
    assert 3 * 92 <= 287


def test_flat_background_removed_from_jpeg():
    from PIL import ImageDraw
    from dobble.images import process
    im = Image.new("RGB", (500, 400), (250, 250, 250))
    d = ImageDraw.Draw(im)
    d.ellipse((120, 60, 380, 320), fill=(200, 40, 40))
    d.ellipse((180, 140, 230, 190), fill=(255, 255, 255))      # bílé oko uvnitř zůstat musí
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=70); buf.seek(0)
    out = process(Image.open(buf))
    a = out.getchannel("A")
    assert a.getpixel((2, 2)) == 0 and a.getpixel((out.width - 3, out.height - 3)) == 0   # rohy průhledné
    cx, cy = out.width // 2, out.height // 2
    assert a.getpixel((cx, cy)) == 255
    # oko (bílé, uvnitř) není průhledné
    ex, ey = round((205 - 120) / 260 * out.width), round((165 - 60) / 260 * out.height)
    assert a.getpixel((ex, ey)) > 200


def test_non_flat_photo_falls_back_to_circle():
    from dobble.images import process
    import random
    rnd = random.Random(1)
    im = Image.new("RGB", (200, 200))
    im.putdata([(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) for _ in range(200 * 200)])
    out = process(im)
    assert out.getchannel("A").getpixel((0, 0)) == 0 and out.getchannel("A").getpixel((100, 100)) == 255
