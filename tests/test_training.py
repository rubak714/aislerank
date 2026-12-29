"""PyTorch is large, so these tests only run where it is installed."""

import pandas as pd
import pytest

torch = pytest.importorskip("torch")
training = pytest.importorskip("aislerank.training")


def test_the_right_order_costs_less_than_the_wrong_one():
    search = torch.tensor([1.0, 0.0])
    products = torch.tensor([[1.0, 0.0], [0.0, 1.0]])
    assert training.loss(search, products, ["E", "I"]) < training.loss(search, products, ["I", "E"])


def test_every_search_is_one_exercise_and_none_is_lost():
    pairs = pd.DataFrame({"query_id": [i // 20 for i in range(300)], "text": "x", "label": "E"})
    plan = training.batches(pairs, seed=0)
    seen = [group.query_id.iloc[0] for batch in plan for group in batch]
    assert sorted(seen) == list(range(15))
    assert max(len(group) for batch in plan for group in batch) == 16
