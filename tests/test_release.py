"""A check that always says yes is no check. So most of these tests expect a no."""

import json

import numpy as np
import pandas as pd
import pytest

from aislerank import release

QUERIES = pd.Series([f"shoe without lace {i}" if i % 4 == 0 else "red shoe" for i in range(400)])
OLD = pd.Series(np.random.default_rng(0).uniform(0.4, 0.8, 400))


def passed(new, p95_ms=10):
    return list(release.inspect(new, OLD, QUERIES, p95_ms).values())


def test_a_method_that_is_better_everywhere_is_released():
    assert passed(OLD + 0.05) == [True, True, True]


def test_a_method_made_worse_on_purpose_is_refused():
    assert passed(OLD - 0.05) == [False, False, True]


def test_a_lucky_method_is_refused():
    noise = pd.Series(np.random.default_rng(1).normal(0, 0.2, 400))
    assert passed(OLD + noise - noise.mean() + 0.001)[0] is False


def test_a_good_average_does_not_hide_a_weak_spot():
    new = OLD + np.where(QUERIES.str.contains("without"), -0.1, 0.1)
    assert passed(new) == [True, False, True]


def test_a_slow_method_is_refused():
    assert passed(OLD + 0.05, p95_ms=500) == [True, True, False]


def test_back_returns_to_the_method_before(monkeypatch, tmp_path):
    monkeypatch.setattr(release, "RELEASED", tmp_path / "released.json")
    assert release.history() == ["keyword"]
    release.RELEASED.write_text(json.dumps(["keyword", "trained"]))
    assert release.back() == "keyword"
    assert release.history() == ["keyword"]
    with pytest.raises(SystemExit):
        release.back()
