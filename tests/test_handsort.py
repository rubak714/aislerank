"""The game must be fair: a perfect sort gets 1, and a sort of the wrong products is refused."""

import pytest

from aislerank import handsort
from aislerank.handsort import SIZE, load, score, table

ROUNDS = [
    {
        "query": "blue mug",
        "products": [
            {"id": "a", "label": "I"},
            {"id": "b", "label": "E"},
            {"id": "c", "label": "S"},
        ],
    }
]


def test_a_perfect_shift_scores_one_and_a_bad_start_is_a_missort():
    assert score(ROUNDS, [["b", "c", "a"]]) == {"ndcg": pytest.approx(1), "missorts": 0}
    bad = score(ROUNDS, [["a", "c", "b"]])
    assert bad["ndcg"] < 0.6
    assert bad["missorts"] == 1


def test_a_sort_of_other_products_is_refused():
    with pytest.raises(ValueError, match="blue mug"):
        score(ROUNDS, [["b", "c", "x"]])


def test_every_round_of_the_game_can_be_won_and_lost():
    for item in load():
        labels = [product["label"] for product in item["products"]]
        assert len(labels) == SIZE
        assert "E" in labels
        assert "I" in labels
        ids = sorted(product["id"] for product in item["products"])
        assert sorted(item["keyword"]) == sorted(item["meaning"]) == ids


def test_the_hand_sort_row_stays_empty_until_there_is_a_file(monkeypatch, tmp_path):
    monkeypatch.setattr(handsort, "MY_SORT", tmp_path / "missing.json")
    assert "shift not worked yet" in table()
