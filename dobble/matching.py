"""Přiřazení souborů (podle názvu a složky) k dlaždicím postav pro hromadný import."""
from __future__ import annotations

import re

from .characters import ALIASES, THEMES
from .tiles import slug


def _tokens(text: str) -> list[str]:
    return [t for t in slug(text).split("-") if t]


def _contains(hay: list[str], needle: list[str]) -> bool:
    n = len(needle)
    return n > 0 and any(hay[i:i + n] == needle for i in range(len(hay) - n + 1))


def tile_catalog() -> dict[str, dict]:
    """slug dlaždice ('frozen-elsa') -> {theme, label, keys:[token-list...]}."""
    cat = {}
    for theme, (_, items) in THEMES.items():
        for label, _emoji in items:
            ls = slug(label)
            keys = [_tokens(label)] + [_tokens(a) for a in ALIASES.get(ls, [])]
            cat[f"{slug(theme)}-{ls}"] = {"theme": theme, "label": label, "slug": ls, "keys": keys}
    return cat


def match_path(path: str, catalog: dict[str, dict] | None = None) -> tuple[str | None, str]:
    """Vrátí (slug dlaždice | None, důvod). `path` může obsahovat složky (Frozen/Elsa.png)."""
    cat = catalog or tile_catalog()
    parts = [p for p in re.split(r"[\\/]+", path) if p]
    stem = re.sub(r"\.[A-Za-z0-9]+$", "", parts[-1]) if parts else ""
    stem_t = _tokens(stem)
    folder_t = [t for p in parts[:-1] for t in _tokens(p)]

    hits: dict[str, int] = {}
    for key, c in cat.items():
        best = max((len(k) for k in c["keys"] if _contains(stem_t, k)), default=0)
        if best:
            hits[key] = best
    if not hits:
        return None, "žádná postava v názvu"

    top = max(hits.values())
    cands = [k for k, v in hits.items() if v == top]
    if len(cands) > 1:
        # „wednesday-enid“: název série není postava, pokud je v souboru i jiná postava
        non_theme = [k for k in cands if cat[k]["slug"] != slug(cat[k]["theme"])]
        if non_theme:
            cands = non_theme
    if len(cands) > 1:
        by_folder = [k for k in cands if _contains(folder_t, _tokens(cat[k]["theme"]))]
        if by_folder:
            cands = by_folder
    if len(cands) > 1:
        return None, "nejednoznačné: " + ", ".join(cat[k]["label"] for k in cands)
    return cands[0], "ok"
