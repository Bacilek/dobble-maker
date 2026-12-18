"""Generování balíčku Dobble = konečná projektivní rovina řádu q.

Karty = přímky, symboly = body. Řád q musí být prvočíslo nebo mocnina prvočísla.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product

SUPPORTED_ORDERS = (2, 3, 4, 5, 7, 8, 9, 11, 13)


def _prime_power(q: int) -> tuple[int, int] | None:
    for p in range(2, q + 1):
        if q % p == 0:
            k, m = 0, q
            while m % p == 0:
                m //= p
                k += 1
            return (p, k) if m == 1 else None
    return None


class GF:
    """Konečné těleso GF(q), prvky 0..q-1 (u q=p^k kódované jako polynomy)."""

    def __init__(self, q: int):
        pk = _prime_power(q)
        if pk is None:
            raise ValueError(f"{q} není prvočíslo ani mocnina prvočísla")
        self.q, (self.p, self.k) = q, pk
        if self.k == 1:
            self.add = [[(a + b) % q for b in range(q)] for a in range(q)]
            self.mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        else:
            mod = self._irreducible()
            self.add = [[self._padd(a, b) for b in range(q)] for a in range(q)]
            self.mul = [[self._pmul(a, b, mod) for b in range(q)] for a in range(q)]

    def _digits(self, a):
        return [(a // self.p ** i) % self.p for i in range(self.k)]

    def _undigits(self, d):
        return sum(c * self.p ** i for i, c in enumerate(d))

    def _padd(self, a, b):
        return self._undigits([(x + y) % self.p for x, y in zip(self._digits(a), self._digits(b))])

    def _pmul(self, a, b, mod):
        p, k = self.p, self.k
        da, db = self._digits(a), self._digits(b)
        prod = [0] * (2 * k - 1)
        for i, x in enumerate(da):
            for j, y in enumerate(db):
                prod[i + j] = (prod[i + j] + x * y) % p
        for i in range(2 * k - 2, k - 1, -1):  # redukce monickým polynomem stupně k
            c = prod[i]
            if c:
                for j in range(k + 1):
                    prod[i - k + j] = (prod[i - k + j] - c * mod[j]) % p
        return self._undigits(prod[:k])

    def _irreducible(self):
        """Najde monický ireducibilní polynom stupně k nad GF(p) (hrubou silou)."""
        p, k = self.p, self.k
        for coeffs in product(range(p), repeat=k):
            poly = list(coeffs) + [1]  # nízké stupně první
            if self._is_irreducible(poly):
                return poly
        raise RuntimeError("ireducibilní polynom nenalezen")

    def _eval(self, poly, x):
        return sum(c * pow(x, i, self.p) for i, c in enumerate(poly)) % self.p

    def _is_irreducible(self, poly):
        # stupně 2 a 3: stačí nemít kořen. Stupně 4+ se zde nepoužívají (q ≤ 13).
        return not any(self._eval(poly, x) == 0 for x in range(self.p))


@dataclass
class Deck:
    order: int
    cards: list[list[int]]  # každá karta = seřazený seznam indexů symbolů
    removed: tuple[int, ...] = ()  # odebrané symboly plné roviny (číslování plné roviny)

    @property
    def symbols_per_card(self) -> int:
        return self.order + 1

    @property
    def symbols_used(self) -> int:
        return len({s for c in self.cards for s in c})


def full_size(order: int) -> int:
    return order * order + order + 1


def build_deck(order: int, n_cards: int | None = None) -> Deck:
    """Vytvoří balíček řádu `order`; volitelně zkrácený na `n_cards` karet."""
    if _prime_power(order) is None:
        raise ValueError(f"Řád {order} není podporován")
    f = GF(order)
    # body/přímky = normalizované trojice (x,y,z): první nenulová složka = 1
    pts = []
    for t in product(range(order), repeat=3):
        nz = next((v for v in t if v), 0)
        if nz == 1:
            pts.append(t)
    assert len(pts) == full_size(order)
    idx = {p: i for i, p in enumerate(pts)}
    cards = []
    for line in pts:
        a, b, c = line
        card = []
        for pt in pts:
            x, y, z = pt
            s = f.add[f.add[f.mul[a][x]][f.mul[b][y]]][f.mul[c][z]]
            if s == 0:
                card.append(idx[pt])
        cards.append(sorted(card))
    if n_cards is not None:
        if not 1 <= n_cards <= len(cards):
            raise ValueError("n_cards mimo rozsah")
        cards = cards[:n_cards]
    return Deck(order, cards)


def verify(deck: Deck) -> list[str]:
    """Vrátí seznam porušení pravidel (prázdný = v pořádku)."""
    errs = []
    k = deck.order + 1
    for i, c in enumerate(deck.cards):
        if len(set(c)) != k:
            errs.append(f"karta {i}: {len(set(c))} symbolů místo {k}")
    for (i, a), (j, b) in combinations(enumerate(deck.cards), 2):
        if len(set(a) & set(b)) != 1:
            errs.append(f"karty {i},{j}: společných {len(set(a) & set(b))}")
    if len({tuple(c) for c in deck.cards}) != len(deck.cards):
        errs.append("duplicitní karty")
    return errs


def plan_options(n_images: int) -> list[dict]:
    """Možnosti balíčků pro dané množství nahraných obrázků."""
    out = []
    for q in SUPPORTED_ORDERS:
        need = full_size(q)
        out.append({
            "order": q,
            "symbols_per_card": q + 1,
            "images_needed": need,
            "cards": need,
            "available": n_images >= need,
            "missing": max(0, need - n_images),
        })
    return out


def best_order(n_images: int) -> int | None:
    ok = [o["order"] for o in plan_options(n_images) if o["available"]]
    return max(ok) if ok else None


# ---------------------------------------------------------------------------
# Libovolný počet různých obrázků: odebírání symbolů (bodů) z plné roviny
# ---------------------------------------------------------------------------
# Odebrání symbolu P musí odebrat i všechny karty, které P obsahují. Kdybychom
# jen vymazali P z karet, dvojice karet, jejichž jediný společný symbol byl P,
# by neměla žádný společný symbol. Zbylé karty (přímky mimo P) se i nadále
# protínají v právě jednom ze zbylých bodů.

def _remap(cards: list[list[int]]) -> list[list[int]]:
    used = sorted({s for c in cards for s in c})
    m = {s: i for i, s in enumerate(used)}
    return [sorted(m[s] for s in c) for c in cards]


def trim_deck(order: int, n_symbols: int, tries: int = 40) -> Deck:
    """Plná rovina řádu `order` zmenšená na právě `n_symbols` různých symbolů.

    Hledá odebrání s co nejmenší ztrátou karet (hladově + náhodné pořadí remíz).
    Může vyjít méně symbolů než požadováno (odebrání jednoho bodu vyřadí další);
    volající si to ověří přes `deck.symbols_used`.
    """
    import random
    from collections import Counter

    full = build_deck(order)
    if n_symbols >= len(full.cards):
        return full
    best = None
    for t in range(tries):
        rng = random.Random(t)
        cards = full.cards
        while len({s for c in cards for s in c}) > n_symbols:
            cnt = Counter(s for c in cards for s in c)
            low = min(cnt.values())
            cands = [s for s, v in cnt.items() if v == low]
            p = rng.choice(cands) if t else min(cands)
            cards = [c for c in cards if p not in c]
            if not cards:
                break
        if not cards:
            continue
        key = (len({s for c in cards for s in c}) == n_symbols, len(cards))
        if best is None or key > best[0]:
            best = (key, cards)
    if best is None:
        raise ValueError("Balíček se nepodařilo zmenšit")
    kept = {s for c in best[1] for s in c}
    removed = tuple(sorted(set(range(len(full.cards))) - kept))
    return Deck(order, _remap(best[1]), removed)


def make_deck(order: int, n_images: int | None = None, n_cards: int | None = None) -> Deck:
    """Balíček řádu `order` pro `n_images` různých obrázků (plný, pokud n_images ≥ n²+n+1)."""
    total = full_size(order)
    deck = build_deck(order) if n_images is None or n_images >= total else trim_deck(order, n_images)
    if n_cards is not None:
        if not 1 <= n_cards <= len(deck.cards):
            raise ValueError(f"Počet karet musí být 1–{len(deck.cards)}")
        deck = Deck(deck.order, _remap(deck.cards[:n_cards]), deck.removed)
    return deck


def candidates(n_images: int) -> list[dict]:
    """Možnosti balíčku pro přesně `n_images` různých obrázků."""
    out = []
    below = None
    for q in SUPPORTED_ORDERS:
        total = full_size(q)
        if total <= n_images:
            below = q
            continue
        if len(out) < 3:
            d = trim_deck(q, n_images)
            if d.symbols_used == n_images and len(d.cards) >= 2:
                out.append(_cand(d, total, n_images, full=False))
    if below:
        d = build_deck(below)
        out.append(_cand(d, full_size(below), n_images, full=True))
    out.sort(key=lambda c: c["order"])
    if out:
        best = max(out, key=lambda c: (c["cards"], c["symbols_per_card"]))
        best["recommended"] = True
    return out


def _cand(d: Deck, total: int, m: int, full: bool) -> dict:
    return {
        "order": d.order,
        "symbols_per_card": d.symbols_per_card,
        "cards": len(d.cards),
        "images_used": d.symbols_used,
        "full": full,
        "spare_images": m - d.symbols_used,
        "removed_symbols": total - d.symbols_used,
        "recommended": False,
    }


def report(deck: Deck) -> dict:
    """Nezávislé ověření balíčku (počty, páry) pro zobrazení uživateli."""
    from collections import Counter
    cards = [set(c) for c in deck.cards]
    pairs = len(cards) * (len(cards) - 1) // 2
    bad = sum(1 for a, b in combinations(cards, 2) if len(a & b) != 1)
    freq = Counter(s for c in cards for s in c)
    hist = Counter(freq.values())
    return {
        "cards": len(cards),
        "symbols_per_card": sorted({len(c) for c in cards}),
        "distinct_images": len(freq),
        "pairs_checked": pairs,
        "pairs_not_exactly_one": bad,
        "appearances_histogram": {str(k): v for k, v in sorted(hist.items())},
        "appearances_min": min(freq.values()),
        "appearances_max": max(freq.values()),
        "duplicate_cards": len(cards) - len({frozenset(c) for c in cards}),
    }


def expected_cards_after_removal(order: int, removed_original_points: set[int]) -> int:
    """Nezávislý výpočet: počet přímek plné roviny, které neprochází žádným odebraným bodem."""
    return sum(1 for c in build_deck(order).cards if not (set(c) & removed_original_points))
