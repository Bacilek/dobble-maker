import io
import math

import pytest
from PIL import Image, ImageDraw

from app import server


def make_png(i: int, transparent: bool = True) -> bytes:
    im = Image.new("RGBA" if transparent else "RGB", (200, 200), (0, 0, 0, 0) if transparent else (255, 255, 255))
    d = ImageDraw.Draw(im)
    col = tuple(int(70 + 180 * abs(math.sin(i * k))) for k in (1.0, 2.1, 3.3))
    if i % 3 == 0:
        d.ellipse((20, 20, 180, 180), fill=col)
    elif i % 3 == 1:
        d.rectangle((30, 50, 170, 150), fill=col)
    else:
        d.polygon([(100, 15), (185, 180), (15, 180)], fill=col)
    d.text((90, 90), str(i), fill=(255, 255, 255))
    out = io.BytesIO()
    im.save(out, "PNG")
    return out.getvalue()


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "ORIG", tmp_path / "orig")
    monkeypatch.setattr(server, "CACHE", tmp_path / "prep")
    server.app.config["TESTING"] = True
    return server.app.test_client()


def upload(client, n):
    data = {"files": [(io.BytesIO(make_png(i, transparent=i % 4 != 0)), f"s{i}.png") for i in range(n)]}
    r = client.post("/api/images", data=data, content_type="multipart/form-data")
    assert r.status_code == 200 and r.json["saved"] == n


def test_plan_follows_image_count(client):
    upload(client, 31)
    d = client.get("/api/images").json
    assert d["count"] == 31 and d["best_order"] == 5
    avail = [p["order"] for p in d["plan"] if p["available"]]
    assert avail == [2, 3, 4, 5]


def test_rejects_too_few_images(client):
    upload(client, 10)
    r = client.post("/api/deck", json={"order": 2, "settings": {}})
    assert r.status_code == 200
    r = client.post("/api/deck", json={"order": 7, "settings": {}})
    assert r.status_code == 400 and "57" in r.json["error"]


def test_deck_and_pdf_full_original(client):
    upload(client, 57)
    r = client.post("/api/deck", json={"order": 7, "cards": 55, "limit": 5, "settings": {"seed": 4}})
    j = r.json
    assert j["cards_total"] == 55 and j["symbols_per_card"] == 8 and j["distinct_images"] == 57
    assert j["grid"] == [2, 3] and j["pages"] == 10
    assert len(j["cards"]) == 5 and all(len(c["symbols"]) == 8 for c in j["cards"])
    r = client.post("/api/pdf", json={"order": 7, "cards": 55, "settings": {"seed": 4}, "page": "A4"})
    assert r.status_code == 200 and r.data[:4] == b"%PDF"
    import fitz
    doc = fitz.open(stream=r.data, filetype="pdf")
    assert doc.page_count == 10
    assert abs(doc[0].rect.width - 595.28) < 1


def test_delete_image(client):
    upload(client, 3)
    ids = [i["id"] for i in client.get("/api/images").json["images"]]
    client.delete(f"/api/images/{ids[0]}")
    assert client.get("/api/images").json["count"] == 2
    client.delete("/api/images")
    assert client.get("/api/images").json["count"] == 0
