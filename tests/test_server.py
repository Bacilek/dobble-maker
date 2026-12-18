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
    monkeypatch.setattr(server, "SAMPLE_CACHE", tmp_path / "samples")
    server.app.config["TESTING"] = True
    return server.app.test_client()


def upload(client, n):
    data = {"files": [(io.BytesIO(make_png(i, transparent=i % 4 != 0)), f"s{i}.png") for i in range(n)]}
    r = client.post("/api/images", data=data, content_type="multipart/form-data")
    assert r.status_code == 200 and r.json["saved"] == n


def test_plan_follows_image_count(client):
    upload(client, 31)
    d = client.get("/api/images").json
    assert d["count"] == 31
    avail = [p["order"] for p in d["plan"] if p["available"]]
    assert avail == [2, 3, 4, 5]
    c = client.get("/api/candidates?images=31").json["candidates"]
    best = [x for x in c if x["recommended"]][0]
    assert (best["order"], best["cards"], best["symbols_per_card"]) == (5, 31, 6)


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


@pytest.mark.parametrize("m,order,cards,spc,used", [(56, 7, 49, 8, 56), (57, 7, 57, 8, 57), (58, 7, 57, 8, 57)])
def test_candidates_recommended(client, m, order, cards, spc, used):
    c = client.get(f"/api/candidates?images={m}").json["candidates"]
    best = [x for x in c if x["recommended"]][0]
    assert (best["order"], best["cards"], best["symbols_per_card"], best["images_used"]) == (order, cards, spc, used)


def test_deck_with_trimmed_images(client):
    upload(client, 56)
    j = client.post("/api/deck", json={"order": 7, "images": 56, "settings": {"seed": 1}}).json
    assert j["cards_total"] == 49 and j["distinct_images"] == 56
    r = client.post("/api/pdf", json={"order": 7, "images": 56, "settings": {"seed": 1}})
    assert r.status_code == 200 and r.data[:4] == b"%PDF"


def test_docx_export(client):
    upload(client, 13)
    r = client.post("/api/docx", json={"order": 3, "settings": {"diameter": 80}})
    assert r.status_code == 200 and r.data[:2] == b"PK"


def test_samples_report(client):
    j = client.get("/api/samples").json["samples"]
    by = {s["id"]: s for s in j}
    assert [s["cards"] for s in j] == [55, 57, 49, 57, 18]
    for s in j:
        assert s["pairs_not_exactly_one"] == 0 and s["cards_match_expected"] and s["duplicate_cards"] == 0
        assert s["pairs_checked"] == s["cards"] * (s["cards"] - 1) // 2
    assert by["orig55"]["appearances_histogram"] == {"6": 1, "7": 14, "8": 42}
    assert by["plus1_ord7"]["images_unused"] == 1 and by["plus1_ord8"]["distinct_images"] == 58


def test_sample_deck_and_pdf_without_uploads(client):
    j = client.post("/api/deck", json={"sample": True, "order": 7, "images": 56, "limit": 3}).json
    assert j["cards_total"] == 49 and len(j["cards"]) == 3
    assert client.get(j["cards"][0]["symbols"][0]["image"]).status_code == 200
    r = client.post("/api/pdf", json={"sample": True, "order": 7, "images": 57, "cards": 55})
    assert r.status_code == 200 and r.data[:4] == b"%PDF"


def test_emoji_import_and_deck(client):
    from dobble.presets import PRESETS
    r = client.post("/api/emoji", json={"text": PRESETS["Zvířátka"]}).json
    assert r["saved"] == 57 and r["failed"] == []
    again = client.post("/api/emoji", json={"text": "🐶🐱 x"}).json
    assert again["saved"] == 0 and again["skipped"] == 2
    assert client.get("/api/images").json["count"] == 57
    j = client.post("/api/deck", json={"order": 7, "settings": {"seed": 1}, "limit": 2}).json
    assert j["cards_total"] == 57 and j["distinct_images"] == 57
    assert client.post("/api/emoji", json={"text": "abc"}).status_code == 400


def test_character_tiles_make_31_card_deck(client):
    r = client.post("/api/tiles", json={}).json
    assert r["saved"] == 31
    assert client.post("/api/tiles", json={"themes": ["Frozen"]}).json["saved"] == 0
    c = client.get("/api/candidates?images=31").json["candidates"]
    best = [x for x in c if x["recommended"]][0]
    assert (best["order"], best["cards"], best["symbols_per_card"], best["images_used"]) == (5, 31, 6, 31)
    assert client.post("/api/pdf", json={"order": 5, "images": 31, "settings": {}}).data[:4] == b"%PDF"


def test_replace_keeps_id_and_order(client):
    upload(client, 3)
    ids = [i["id"] for i in client.get("/api/images").json["images"]]
    new = (io.BytesIO(make_png(99)), "nova.png")
    r = client.post(f"/api/images/{ids[1]}/replace", data={"file": new}, content_type="multipart/form-data")
    assert r.status_code == 200
    after = client.get("/api/images").json["images"]
    assert [i["id"] for i in after] == ids and after[1]["name"] == "nova.png"
    assert client.get(f"/img/{ids[1]}.png").status_code == 200
    bad = client.post(f"/api/images/{ids[1]}/replace", data={"file": (io.BytesIO(b"x"), "a.txt")}, content_type="multipart/form-data")
    assert bad.status_code == 400
    assert client.post("/api/images/9999/replace", data={"file": (io.BytesIO(make_png(1)), "a.png")}, content_type="multipart/form-data").status_code == 404


def test_tile_theme_search_terms(client):
    t = client.get("/api/tiles/themes").json
    assert sum(len(v) for v in t.values()) == 31
    assert all(x["query"] for v in t.values() for x in v)


def test_import_by_filename_replaces_tiles(client):
    client.post("/api/tiles", json={})
    before = [i["id"] for i in client.get("/api/images").json["images"]]
    files = [(io.BytesIO(make_png(1)), "x"), (io.BytesIO(make_png(2)), "x"), (io.BytesIO(make_png(3)), "x"),
             (io.BytesIO(make_png(4)), "x"), (io.BytesIO(make_png(5)), "x"), (io.BytesIO(b"zzz"), "x")]
    paths = ["Frozen/Elsa.png", "01_dumbledore.PNG", "Wednesday/Enid (1).png", "hans-elsa.png", "neznama.png", "poznamky.txt"]
    data = {"files": files, "paths": paths}
    r = client.post("/api/import", data=data, content_type="multipart/form-data").json
    assert sorted(x["label"] for x in r["replaced"]) == ["Brumbál", "Elsa", "Enid"]
    assert len(r["unmatched"]) == 2                      # nejednoznačné + neznámé; .txt se ignoruje
    assert len(r["missing"]) == 31 - 3
    assert [i["id"] for i in client.get("/api/images").json["images"]] == before   # id i pořadí zůstaly
    # druhý import téže postavy znovu nahradí (dlaždice zůstala dohledatelná) a duplicita v jedné dávce se hlásí
    data = {"files": [(io.BytesIO(make_png(6)), "x"), (io.BytesIO(make_png(7)), "x")], "paths": ["elsa.png", "Frozen/elsa-2.png"]}
    r = client.post("/api/import", data=data, content_type="multipart/form-data").json
    assert len(r["replaced"]) == 1 and len(r["duplicates"]) == 1


def test_import_can_add_unmatched(client):
    client.post("/api/tiles", json={"themes": ["Frozen"]})
    data = {"files": [(io.BytesIO(make_png(1)), "x")], "paths": ["cokoli.png"], "add_unmatched": "1"}
    r = client.post("/api/import", data=data, content_type="multipart/form-data").json
    assert r["added"] == 1 and client.get("/api/images").json["count"] == 7
