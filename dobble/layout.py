"""Rozložení symbolů na kulaté kartě: proměnlivá velikost, rotace, bez překryvů."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, asdict


@dataclass
class Settings:
    card_diameter_mm: float = 90.0
    margin_mm: float = 3.0          # odstup symbolů od okraje karty
    gap_mm: float = 1.0             # minimální mezera mezi symboly
    min_scale: float = 0.55         # nejmenší symbol vůči největšímu
    max_scale: float = 1.0
    rotate: bool = True
    seed: int = 1


@dataclass
class Placement:
    symbol: int
    x: float      # střed vůči středu karty, mm
    y: float
    size: float   # průměr opsané kružnice symbolu, mm
    rot: float    # stupně
    draw: float = 0.0  # strana kresleného čtverce obrázku, mm (0 = rovno `size`)


def _try_place(sizes, R, gap, rng, tries=250):
    """Zkusí umístit kruhy o daných průměrech do kruhu o poloměru R."""
    placed = []  # (x, y, r)
    for d in sizes:
        r = d / 2
        best = None
        for _ in range(tries):
            ang = rng.uniform(0, 2 * math.pi)
            rad = (R - r) * math.sqrt(rng.random())
            x, y = rad * math.cos(ang), rad * math.sin(ang)
            # kolize s již umístěnými; skóre = nejmenší volný prostor (hustší sbalení)
            clear = min((math.hypot(x - px, y - py) - pr - r for px, py, pr in placed),
                        default=R)
            if clear < gap:
                continue
            score = clear
            if best is None or score < best[0]:
                best = (score, x, y)
        if best is None:
            return None
        placed.append((best[1], best[2], r))
    return placed


def layout_card(symbols: list[int], card_index: int, s: Settings) -> list[Placement]:
    """Deterministické (seed + číslo karty) rozložení symbolů jedné karty."""
    rng = random.Random(f"{s.seed}:{card_index}")
    k = len(symbols)
    R = s.card_diameter_mm / 2 - s.margin_mm
    scales = [rng.uniform(s.min_scale, s.max_scale) for _ in range(k)]
    order = sorted(range(k), key=lambda i: -scales[i])  # největší první
    # odhad základní velikosti: plocha ~ 68 % kruhu
    area = 0.68 * math.pi * R * R
    base = math.sqrt(area / (math.pi / 4 * sum(sc * sc for sc in scales)))
    placed = None
    for attempt in range(400):
        sizes = [base * scales[i] for i in order]
        placed = _try_place(sizes, R, s.gap_mm, rng)
        if placed:
            break
        base *= 0.97 if attempt % 8 else 0.9
    if not placed:
        raise RuntimeError(f"Kartu {card_index} se nepodařilo rozložit")
    out = []
    for i, (x, y, r) in zip(order, placed):
        out.append(Placement(symbols[i], x, y, 2 * r,
                             rng.uniform(0, 360) if s.rotate else 0.0))
    # zamíchat pořadí vykreslování, aby nebyl největší vždy první
    rng.shuffle(out)
    return out


def layout_deck(cards: list[list[int]], s: Settings) -> list[list[Placement]]:
    return [layout_card(c, i, s) for i, c in enumerate(cards)]


def placements_to_json(pl: list[Placement]):
    return [asdict(p) for p in pl]


def check(pl: list[Placement], s: Settings) -> list[str]:
    """Kontrola: uvnitř karty a bez překryvů."""
    errs = []
    R = s.card_diameter_mm / 2
    for p in pl:
        if math.hypot(p.x, p.y) + p.size / 2 > R + 1e-6:
            errs.append("symbol přesahuje kartu")
    for i, a in enumerate(pl):
        for b in pl[i + 1:]:
            if math.hypot(a.x - b.x, a.y - b.y) < (a.size + b.size) / 2 - 1e-6:
                errs.append("překryv symbolů")
    return errs


def with_draw_sizes(layouts, ratio_of_symbol):
    """Doplní `draw` = průměr / poměr obsahu, aby obrázek po natočení nepřesáhl svou kružnici."""
    import dataclasses
    return [[dataclasses.replace(p, draw=p.size / ratio_of_symbol(p.symbol)) for p in pl] for pl in layouts]
