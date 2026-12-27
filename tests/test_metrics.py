"""If the ruler is wrong, every measurement is wrong. So the scores are compared with
results that were calculated without the program.
"""

import numpy as np
import pytest

from aislerank.metrics import ndcg, paired_difference, reciprocal_rank


def test_ndcg_matches_a_calculation_by_hand():
    # shown: 0.1/log2(2) + 1/log2(3), ideal: 1/log2(2) + 0.1/log2(3)
    assert ndcg(["S", "E"]) == pytest.approx((0.1 + 0.63093) / (1 + 0.063093), abs=1e-5)


def test_ndcg_is_one_for_the_best_order_and_ignores_places_after_k():
    assert ndcg(["E", "E", "S", "C", "I"]) == pytest.approx(1)
    assert ndcg(["E", "I", "S"], k=1) == pytest.approx(1)
    assert ndcg(["I", "E"], k=1) == 0


def test_ndcg_without_anything_useful_is_zero():
    assert ndcg(["I", "I"]) == 0


def test_reciprocal_rank_counts_only_exact_matches():
    assert reciprocal_rank(["S", "I", "E", "E"]) == pytest.approx(1 / 3)
    assert reciprocal_rank(["S", "E"], k=1) == 0


def test_a_steady_gain_is_proven_and_noise_is_not():
    old = np.random.default_rng(1).random(400)
    assert paired_difference(old + 0.05, old)["low"] > 0
    noise = np.random.default_rng(2).normal(0, 0.2, 400)
    result = paired_difference(old + noise, old)
    assert result["low"] < 0 < result["high"]
