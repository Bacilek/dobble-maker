import pytest

from dobble.engine import build_deck
from dobble.layout import Settings, layout_card, layout_deck, check


@pytest.mark.parametrize("q", [2, 3, 5, 7, 8, 9])
def test_layout_no_overlap_and_inside(q):
    s = Settings(seed=3)
    d = build_deck(q)
    for i, c in enumerate(d.cards[:12]):
        pl = layout_card(c, i, s)
        assert len(pl) == q + 1
        assert check(pl, s) == []
        assert {p.symbol for p in pl} == set(c)


def test_deterministic_and_seed_changes():
    d = build_deck(7, 55)
    s = Settings(seed=5)
    assert layout_card(d.cards[0], 0, s) == layout_card(d.cards[0], 0, s)
    assert layout_card(d.cards[0], 0, s) != layout_card(d.cards[0], 0, Settings(seed=6))


def test_sizes_vary():
    d = build_deck(7)
    pl = layout_card(d.cards[0], 0, Settings())
    sizes = [p.size for p in pl]
    assert max(sizes) / min(sizes) > 1.2
