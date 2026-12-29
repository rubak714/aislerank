"""A tiny competition with two searches, small enough to know the right result by heart."""

import pandas as pd
import pytest

from aislerank import evaluate
from aislerank.evaluate import by_score, rank_all, summarise


class FixedIndex:
    """Stands in for the language model, so the tests need no download."""

    def __init__(self, products, folder=None):
        self.products = products

    def score(self, query, product_ids):
        return [float("good" in self.products[pid]) for pid in product_ids]


@pytest.fixture
def pairs():
    return pd.DataFrame(
        {
            "query_id": [1, 1, 2, 2],
            "query": ["mug without handle"] * 2 + ["red chair"] * 2,
            "product_id": ["a", "b", "c", "a"],
            "text": ["mug", "good cup", "good red chair", "mug"],
            "label": ["I", "E", "E", "I"],
        }
    )


def test_equal_scores_keep_the_order_they_came_in():
    assert by_score(["a", "b", "c"], [1, 2, 1]) == ["b", "a", "c"]


def test_every_ranker_is_judged_on_every_query(pairs, monkeypatch):
    monkeypatch.setattr(evaluate, "MeaningIndex", FixedIndex)
    monkeypatch.setattr(evaluate, "fuse_rankings", lambda rankings: rankings[1])
    results, slow = rank_all(pairs)
    report = summarise(results, slow)
    assert report["queries"] == 2
    assert report["rankers"]["meaning"]["first_is_exact"] == 1
    assert report["rankers"]["keyword"]["first_is_irrelevant"] == 0.5
    assert report["rankers"]["fused"] == report["rankers"]["meaning"]
    assert report["kinds"]["says without, not or no"]["queries"] == 1
