"""Lokální webová aplikace Dobble Maker (Flask)."""
from __future__ import annotations

import re
import threading
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory
from werkzeug.utils import secure_filename

from dobble.engine import SUPPORTED_ORDERS, best_order, build_deck, full_size, plan_options, verify
from dobble.images import prepare_symbol
from dobble.layout import Settings, layout_deck, placements_to_json
from dobble.pdf import PAGES, grid_for, render_pdf

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ORIG = DATA / "originals"
CACHE = DATA / "prepared"
PORT = 8765
ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}

app = Flask(__name__, static_folder=str(Path(__file__).parent / "static"), static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024
_lock = threading.Lock()


def _images() -> list[dict]:
    """Knihovna obrázků seřazená podle pořadí nahrání (prefix 0001_...)."""
    ORIG.mkdir(parents=True, exist_ok=True)
    out = []
    for f in sorted(ORIG.iterdir()):
        m = re.match(r"(\d+)_(.*)", f.name)
        if m and f.suffix.lower() in ALLOWED:
            out.append({"id": int(m.group(1)), "name": m.group(2), "file": f})
    return out


def _prepared(item: dict) -> Path:
    dst = CACHE / f"{item['id']}.png"
    if not dst.exists():
        prepare_symbol(item["file"], dst)
    return dst


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/images")
def api_images():
    imgs = _images()
    return jsonify({
        "images": [{"id": i["id"], "name": i["name"]} for i in imgs],
        "count": len(imgs),
        "plan": plan_options(len(imgs)),
        "best_order": best_order(len(imgs)),
    })


@app.post("/api/images")
def api_upload():
    with _lock:
        existing = _images()
        next_id = max((i["id"] for i in existing), default=0) + 1
        saved, rejected = 0, []
        for f in request.files.getlist("files"):
            name = secure_filename(f.filename or "") or "obrazek.png"
            if Path(name).suffix.lower() not in ALLOWED:
                rejected.append(f.filename)
                continue
            dst = ORIG / f"{next_id:04d}_{name}"
            f.save(dst)
            try:
                prepare_symbol(dst, CACHE / f"{next_id}.png")
            except Exception:
                dst.unlink(missing_ok=True)
                rejected.append(f.filename)
                continue
            next_id += 1
            saved += 1
    return jsonify({"saved": saved, "rejected": rejected})


@app.delete("/api/images/<int:img_id>")
def api_delete(img_id: int):
    with _lock:
        for i in _images():
            if i["id"] == img_id:
                i["file"].unlink(missing_ok=True)
                (CACHE / f"{img_id}.png").unlink(missing_ok=True)
    return jsonify({"ok": True})


@app.delete("/api/images")
def api_clear():
    with _lock:
        for i in _images():
            i["file"].unlink(missing_ok=True)
        if CACHE.exists():
            for f in CACHE.glob("*.png"):
                f.unlink()
    return jsonify({"ok": True})


@app.get("/img/<int:img_id>.png")
def api_img(img_id: int):
    for i in _images():
        if i["id"] == img_id:
            return send_file(_prepared(i), mimetype="image/png", max_age=3600)
    return ("", 404)


def _parse_request():
    body = request.get_json(force=True)
    order = int(body["order"])
    if order not in SUPPORTED_ORDERS:
        raise ValueError(f"Nepodporovaný řád {order}")
    imgs = _images()
    need = full_size(order)
    if len(imgs) < need:
        raise ValueError(f"Řád {order} potřebuje {need} obrázků, nahráno je {len(imgs)}")
    n_cards = int(body["cards"]) if body.get("cards") else None
    st = body.get("settings", {})
    s = Settings(
        card_diameter_mm=float(st.get("diameter", 83)),
        margin_mm=float(st.get("margin", 3)),
        gap_mm=float(st.get("gap", 1)),
        min_scale=float(st.get("min_scale", 0.55)),
        max_scale=float(st.get("max_scale", 1.0)),
        rotate=bool(st.get("rotate", True)),
        seed=int(st.get("seed", 1)),
    )
    if not (30 <= s.card_diameter_mm <= 200):
        raise ValueError("Průměr karty musí být 30–200 mm")
    if not (0.1 <= s.min_scale <= s.max_scale <= 1.0):
        raise ValueError("Velikosti symbolů: 0,1 ≤ min ≤ max ≤ 1")
    deck = build_deck(order, n_cards)
    # symbol i -> i-tý nahraný obrázek; použijí se jen ty, které karty skutečně obsahují
    used = sorted({sym for c in deck.cards for sym in c})
    return deck, s, imgs, used, body


@app.post("/api/deck")
def api_deck():
    try:
        deck, s, imgs, used, body = _parse_request()
        limit = int(body.get("limit", 0)) or len(deck.cards)
        cards = deck.cards[:limit]
        layouts = layout_deck(cards, s)
    except (ValueError, RuntimeError, KeyError) as e:
        return jsonify({"error": str(e)}), 400
    page = body.get("page", "A4")
    cols, rows = grid_for(page, s.card_diameter_mm) if page in PAGES else (0, 0)
    per = cols * rows
    return jsonify({
        "order": deck.order,
        "symbols_per_card": deck.symbols_per_card,
        "cards_total": len(deck.cards),
        "distinct_images": len(used),
        "grid": [cols, rows],
        "pages": -(-len(deck.cards) // per) if per else None,
        "cards": [{"index": i, "symbols": [dict(p, image=imgs[p["symbol"]]["id"])
                                            for p in placements_to_json(pl)]}
                  for i, pl in enumerate(layouts)],
    })


@app.post("/api/pdf")
def api_pdf():
    try:
        deck, s, imgs, used, body = _parse_request()
        layouts = layout_deck(deck.cards, s)
        paths = {sym: _prepared(imgs[sym]) for sym in used}
        page = body.get("page", "A4")
        if page not in PAGES:
            raise ValueError("Neznámý formát papíru")
        data = render_pdf(layouts, paths, s, page, bool(body.get("cut_line", True)))
    except (ValueError, RuntimeError, KeyError) as e:
        return jsonify({"error": str(e)}), 400
    import io
    return send_file(io.BytesIO(data), mimetype="application/pdf", as_attachment=True,
                     download_name=f"dobble_{len(deck.cards)}_karet.pdf")


@app.get("/api/verify/<int:order>")
def api_verify(order: int):
    return jsonify({"errors": verify(build_deck(order))})


def main():
    DATA.mkdir(exist_ok=True)
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
