"""How good is a ranking, and is one ranker really better than another?"""

import numpy as np

# The gains Amazon's paper uses: an exact match is worth ten substitutes.
GAIN = {"E": 1.0, "S": 0.1, "C": 0.01, "I": 0.0}


def ndcg(labels: list[str], k: int = 10) -> float:
    """labels: the judgement of each product, in the order the ranker put them."""
    gains = np.array([GAIN[label] for label in labels])
    discount = 1 / np.log2(np.arange(2, k + 2))
    best = np.sort(gains)[::-1][:k]
    ideal = float(best @ discount[: len(best)])
    shown = gains[:k]
    return float(shown @ discount[: len(shown)]) / ideal if ideal else 0.0


def reciprocal_rank(labels: list[str], k: int = 10) -> float:
    """1 if the first product is an exact match, 1/2 if it is the second, 0 after k."""
    return next((1 / place for place, label in enumerate(labels[:k], 1) if label == "E"), 0.0)
