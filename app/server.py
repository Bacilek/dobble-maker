"""Lokální webová aplikace Dobble Maker (Flask)."""
from __future__ import annotations

import io
import re
import threading
import webbrowser
from pathlib import Path

from PIL import Image
from flask import Flask, jsonify, request, send_file, send_from_directory
from werkzeug.utils import secure_filename

from dobble.docx_export import render_docx
from dobble.emoji import codepoints, save_emoji, split_emoji
from dobble.characters import SEARCH_TERMS, THEMES, all_items
from dobble.images import save_symbol
from dobble.matching import match_path, tile_catalog
from dobble.presets import PRESETS
from dobble.tiles import render_tile, slug
from dobble.engine import SUPPORTED_ORDERS, candidates, full_size, make_deck, plan_options, verify
from dobble.images import prepare_symbol, symbol_ratio
from dobble.layout import Settings, layout_deck, placements_to_json, with_draw_sizes
from dobble.pdf import PAGES, grid_for, render_pdf
from dobble.samples import SAMPLES, explain, sample_info, sample_symbols

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ORIG = DATA / "originals"
CACHE = DATA / "prepared"
SAMPLE_CACHE = DATA / "samples"
PORT = 8765
ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}

app = Flask(__name__, static_folder=str(Path(__file__).parent / "static"), static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024
_lock = threading.Lock()


# ---------------------------------------------------------------- knihovna obrázků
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


def _sources(body: dict, need: int) -> list[dict]:
    """Obrázky pro symboly 0..need-1: syntetické (testovací sada) nebo nahrané."""
    if body.get("sample"):
        paths = sample_symbols(need, SAMPLE_CACHE)
        return [{"url": f"/sample/{i}.png", "path": p} for i, p in enumerate(paths)]
    imgs = _images()
    if len(imgs) < need:
        raise ValueError(f"Potřeba {need} obrázků, nahráno je {len(imgs)}")
    return [{"url": f"/img/{i['id']}.png", "path": _prepared(i)} for i in imgs[:need]]


def _layouts(deck, s, srcs, limit=None):
    lay = layout_deck(deck.cards[:limit] if limit else deck.cards, s)
    return with_draw_sizes(lay, lambda sym: symbol_ratio(srcs[sym]["path"]))


# ---------------------------------------------------------------- stránky a knihovna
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
    })


@app.get("/api/candidates")
def api_candidates():
    m = request.args.get("images", type=int)
    if not m or m < 7 or m > 400:
        return jsonify({"error": "Počet různých obrázků musí být 7–400"}), 400
    return jsonify({"images": m, "candidates": candidates(m)})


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


@app.get("/api/emoji/presets")
def api_emoji_presets():
    return jsonify(PRESETS)


@app.post("/api/emoji")
def api_emoji():
    """Přidá emoji z textu do knihovny (každé emoji = jeden symbol, bez duplicit)."""
    text = (request.get_json(force=True) or {}).get("text", "")
    glyphs = split_emoji(text)
    if not glyphs:
        return jsonify({"error": "Nenalezeno žádné emoji. Vložte emoji (např. 🐶🐱🍎)."}), 400
    saved, skipped, failed = 0, 0, []
    with _lock:
        have = {i["name"] for i in _images()}
        next_id = max((i["id"] for i in _images()), default=0) + 1
        for g in glyphs:
            name = f"emoji-{codepoints(g)}.png"
            if name in have:
                skipped += 1
                continue
            dst = ORIG / f"{next_id:04d}_{name}"
            try:
                save_emoji(g, dst)
                prepare_symbol(dst, CACHE / f"{next_id}.png")
            except Exception:
                dst.unlink(missing_ok=True)
                failed.append(g)
                continue
            next_id += 1
            saved += 1
    return jsonify({"saved": saved, "skipped": skipped, "failed": failed})


@app.get("/api/tiles/themes")
def api_tile_themes():
    return jsonify({t: [{"label": lbl, "query": SEARCH_TERMS.get(lbl, f"{lbl} {t}")} for lbl, _ in items]
                    for t, (_, items) in THEMES.items()})


@app.post("/api/tiles")
def api_tiles():
    """Přidá zástupné dlaždice postav vybraných témat (nebo všech) do knihovny."""
    names = (request.get_json(force=True) or {}).get("themes") or None
    items = list(all_items(names))
    if not items:
        return jsonify({"error": "Neznámé téma"}), 400
    saved, skipped = 0, 0
    with _lock:
        have = {i["name"] for i in _images()}
        next_id = max((i["id"] for i in _images()), default=0) + 1
        for theme, color, label, emoji in items:
            name = f"tile-{slug(theme)}-{slug(label)}.png"
            if name in have:
                skipped += 1
                continue
            dst = ORIG / f"{next_id:04d}_{name}"
            save_symbol(render_tile(label, emoji, color), dst)
            prepare_symbol(dst, CACHE / f"{next_id}.png")
            next_id += 1
            saved += 1
    return jsonify({"saved": saved, "skipped": skipped})


@app.post("/api/images/<int:img_id>/replace")
def api_replace(img_id: int):
    """Nahradí obrázek (např. zástupnou dlaždici) novým; id i pořadí zůstanou, takže se balíček nezmění."""
    f = request.files.get("file")
    if f is None:
        return jsonify({"error": "Chybí soubor"}), 400
    name = secure_filename(f.filename or "") or "obrazek.png"
    if Path(name).suffix.lower() not in ALLOWED:
        return jsonify({"error": "Nepodporovaný formát"}), 400
    with _lock:
        old = next((i for i in _images() if i["id"] == img_id), None)
        if old is None:
            return jsonify({"error": "Obrázek nenalezen"}), 404
        dst = ORIG / f"{img_id:04d}_{name}"
        tmp = ORIG / f"tmp_{img_id}{dst.suffix}"
        f.save(tmp)
        try:
            prepare_symbol(tmp, CACHE / f"{img_id}.new.png")
        except Exception:
            tmp.unlink(missing_ok=True)
            (CACHE / f"{img_id}.new.png").unlink(missing_ok=True)
            return jsonify({"error": "Soubor se nepodařilo zpracovat"}), 400
        old["file"].unlink(missing_ok=True)
        tmp.replace(dst)
        (CACHE / f"{img_id}.new.png").replace(CACHE / f"{img_id}.png")
    return jsonify({"ok": True})


@app.post("/api/import")
def api_import():
    """Hromadný import: soubory (i z více složek) se podle názvu přiřadí k dlaždicím postav a nahradí je.

    Pole `paths` (souběžné s `files`) nese relativní cestu včetně složek; `add_unmatched=1`
    přidá nepřiřazené soubory jako nové obrázky."""
    files = request.files.getlist("files")
    paths = request.form.getlist("paths")
    add_unmatched = request.form.get("add_unmatched") == "1"
    cat = tile_catalog()
    out = {"replaced": [], "unmatched": [], "duplicates": [], "rejected": [], "added": 0}
    used: set[str] = set()
    with _lock:
        imgs = _images()
        by_key = {}
        for i in imgs:
            m = re.match(r"(?:tile|char)-(.+)\.png$", i["name"])
            if m and m.group(1) in cat:
                by_key[m.group(1)] = i
        next_id = max((i["id"] for i in imgs), default=0) + 1
        for n, f in enumerate(files):
            path = paths[n] if n < len(paths) and paths[n] else (f.filename or "")
            base = Path(path.replace("\\", "/")).name
            if Path(base).suffix.lower() not in ALLOWED:
                continue                       # složky obsahují i jiné soubory; ticho
            key, why = match_path(path, cat)
            target = by_key.get(key) if key else None
            if key and target is None:
                why = "dlaždice této postavy v knihovně není"
            if target is not None and key in used:
                out["duplicates"].append({"file": path, "label": cat[key]["label"]})
                continue
            tmp = ORIG / f"tmp_import{Path(base).suffix.lower()}"
            f.save(tmp)
            try:
                if target is not None:
                    dst = ORIG / f"{target['id']:04d}_char-{key}.png"
                    prepare_symbol(tmp, CACHE / f"{target['id']}.new.png")
                    target["file"].unlink(missing_ok=True)
                    Image.open(tmp).convert("RGBA").save(dst)   # původní uložen jako PNG (přípona = jméno)
                    (CACHE / f"{target['id']}.new.png").replace(CACHE / f"{target['id']}.png")
                    used.add(key)
                    out["replaced"].append({"file": path, "label": cat[key]["label"]})
                elif add_unmatched:
                    dst = ORIG / f"{next_id:04d}_{secure_filename(base) or 'obrazek.png'}"
                    tmp.replace(dst)
                    prepare_symbol(dst, CACHE / f"{next_id}.png")
                    next_id += 1
                    out["added"] += 1
                else:
                    out["unmatched"].append({"file": path, "why": why})
            except Exception:
                out["rejected"].append(path)
            finally:
                tmp.unlink(missing_ok=True)
        out["missing"] = [cat[m.group(1)]["label"] for i in _images()
                          if (m := re.match(r"tile-(.+)\.png$", i["name"])) and m.group(1) in cat]
    return jsonify(out)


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


@app.get("/sample/<int:i>.png")
def api_sample_img(i: int):
    if not 0 <= i < 400:
        return ("", 404)
    return send_file(sample_symbols(i + 1, SAMPLE_CACHE)[i], mimetype="image/png", max_age=3600)


# ---------------------------------------------------------------- balíček, PDF, DOCX
def _parse_request():
    body = request.get_json(force=True)
    order = int(body["order"])
    if order not in SUPPORTED_ORDERS:
        raise ValueError(f"Nepodporovaný řád {order}")
    n_images = int(body["images"]) if body.get("images") else None
    n_cards = int(body["cards"]) if body.get("cards") else None
    st = body.get("settings", {})
    s = Settings(
        card_diameter_mm=float(st.get("diameter", 90)),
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
    deck = make_deck(order, n_images, n_cards)
    srcs = _sources(body, deck.symbols_used)
    return deck, s, srcs, body


@app.post("/api/deck")
def api_deck():
    try:
        deck, s, srcs, body = _parse_request()
        limit = int(body.get("limit", 0)) or len(deck.cards)
        layouts = _layouts(deck, s, srcs, limit)
    except (ValueError, RuntimeError, KeyError) as e:
        return jsonify({"error": str(e)}), 400
    page = body.get("page", "A4")
    cols, rows = grid_for(page, s.card_diameter_mm) if page in PAGES else (0, 0)
    per = cols * rows
    return jsonify({
        "order": deck.order,
        "symbols_per_card": deck.symbols_per_card,
        "cards_total": len(deck.cards),
        "distinct_images": deck.symbols_used,
        "grid": [cols, rows],
        "pages": -(-len(deck.cards) // per) if per else None,
        "cards": [{"index": i, "symbols": [dict(p, image=srcs[p["symbol"]]["url"])
                                            for p in placements_to_json(pl)]}
                  for i, pl in enumerate(layouts)],
        "card_symbols": deck.cards[:limit],
    })


def _export(kind: str):
    try:
        deck, s, srcs, body = _parse_request()
        page = body.get("page", "A4")
        if page not in PAGES:
            raise ValueError("Neznámý formát papíru")
        layouts = _layouts(deck, s, srcs)
        paths = {i: src["path"] for i, src in enumerate(srcs)}
        cut = bool(body.get("cut_line", True))
        if kind == "pdf":
            data = render_pdf(layouts, paths, s, page, cut)
            mime, ext = "application/pdf", "pdf"
        else:
            data = render_docx(layouts, paths, s, page, cut)
            mime, ext = ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx")
    except (ValueError, RuntimeError, KeyError) as e:
        return jsonify({"error": str(e)}), 400
    return send_file(io.BytesIO(data), mimetype=mime, as_attachment=True,
                     download_name=f"dobble_{len(deck.cards)}_karet.{ext}")


@app.post("/api/pdf")
def api_pdf():
    return _export("pdf")


@app.post("/api/docx")
def api_docx():
    return _export("docx")


# ---------------------------------------------------------------- testovací sady
@app.get("/api/samples")
def api_samples():
    return jsonify({"samples": [explain(sid) | {"cards_param": sample_info(sid)["cards"]}
                                for sid, *_ in SAMPLES]})


@app.get("/api/verify/<int:order>")
def api_verify(order: int):
    from dobble.engine import build_deck
    return jsonify({"errors": verify(build_deck(order))})


def main():
    DATA.mkdir(exist_ok=True)
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
