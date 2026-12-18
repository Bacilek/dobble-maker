import pytest
from collections import Counter

from dobble.engine import SUPPORTED_ORDERS, build_deck, full_size, verify, best_order


@pytest.mark.parametrize("q", SUPPORTED_ORDERS)
def test_full_deck_is_projective_plane(q):
    d = build_deck(q)
    assert len(d.cards) == q * q + q + 1
    assert verify(d) == []
    cnt = Counter(s for c in d.cards for s in c)
    assert len(cnt) == full_size(q)
    assert set(cnt.values()) == {q + 1}


def test_original_dobble_numbers():
    d = build_deck(7)
    assert (len(d.cards), d.symbols_per_card) == (57, 8)
    t = build_deck(7, 55)
    assert len(t.cards) == 55 and verify(t) == []
    assert t.symbols_used == 57


def test_truncated_deck_keeps_property():
    t = build_deck(5, 20)
    assert verify(t) == []


def test_best_order():
    assert best_order(6) is None
    assert best_order(7) == 2
    assert best_order(56) == 5
    assert best_order(57) == 7
    assert best_order(100) == 9


def test_invalid_order():
    with pytest.raises(ValueError):
        build_deck(6)
