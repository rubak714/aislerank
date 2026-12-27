"""How good is a ranking, and is one ranker really better than another?

Three questions, each answered by one function:

1. ndcg: how good is this shelf, compared with the best possible shelf?
2. reciprocal_rank: how far does a shopper have to look for the first exact match?
3. paired_difference: is one machine really better, or was it only lucky today?

Letters: E is exact, S is a substitute, C goes together with it, I is irrelevant.
"""

import numpy as np

# The gains Amazon's paper uses: an exact match is worth ten substitutes.
GAIN = {"E": 1.0, "S": 0.1, "C": 0.01, "I": 0.0}


def ndcg(labels: list[str], k: int = 10) -> float:
    """labels: the judgement of each product, in the order the ranker put them."""
    gains = np.array([GAIN[label] for label in labels])
    # The front of the shelf counts most, because people look there first.
    # Place 1 counts 1.00, place 2 counts 0.63, place 3 counts 0.50, and so on.
    discount = 1 / np.log2(np.arange(2, k + 2))
    # The best possible shelf: the same products, best ones first.
    best = np.sort(gains)[::-1][:k]
    ideal = float(best @ discount[: len(best)])
    shown = gains[:k]
    # My points divided by the best possible points. A perfect shelf gets 1, whatever the search.
    return float(shown @ discount[: len(shown)]) / ideal if ideal else 0.0


def reciprocal_rank(labels: list[str], k: int = 10) -> float:
    """1 if the first product is an exact match, 1/2 if it is the second, 0 after k."""
    # Walk along the shelf and stop at the first exact match.
    return next((1 / place for place, label in enumerate(labels[:k], 1) if label == "E"), 0.0)


def paired_difference(new: np.ndarray, old: np.ndarray, rounds: int = 5000, seed: int = 0) -> dict:
    """Mean gain per query with a 95% bootstrap interval. Both rankers see the same queries."""
    # For every search: how much better was the new machine than the old one?
    gain = np.asarray(new) - np.asarray(old)
    # Would the result be the same with other shoppers? Pretend: draw the same number of searches
    # again, at random, where a search may come twice. Do this 5,000 times.
    picks = np.random.default_rng(seed).integers(0, len(gain), (rounds, len(gain)))
    # Cut off the most extreme 5% of these pretended days. What is left is the honest range.
    # If zero is inside, the machine may just have been lucky.
    low, high = np.percentile(gain[picks].mean(axis=1), [2.5, 97.5])
    return {"mean": float(gain.mean()), "low": float(low), "high": float(high)}
