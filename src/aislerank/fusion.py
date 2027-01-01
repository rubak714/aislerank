"""Combine keyword search and search by meaning into one list.

Two friends help you choose a present. One listens to every word you say, the other understands what
you mean. They make different mistakes, so it can be clever to ask both.

Problem: their points cannot be added. Keyword search may give 23.7 and the model 0.61, and nobody
can say which one is "more". It would be like adding metres and kilos.
Input: several rankings of the same products, best first.
Output: one ranking, best first.

Why this way: I throw the points away and keep only the places. Place 1 means the same for both
friends. Each list gives 1 / (60 + place), and a product collects from every list. The long name is
reciprocal rank fusion. 60 is the number from the original paper, and I did not tune it.
Related: evaluate.py measures if it really helps, metrics.py keeps the score.
To test it: pytest tests/test_my_core_logic.py
"""

# A big number here makes the first places almost equal, so one loud friend cannot decide alone.
# With 0 instead, place 1 would count twice as much as place 2.
SOFTNESS = 60


def fuse_rankings(rankings: list[list[str]]) -> list[str]:
    """Merge several rankings of product IDs, best first, into one.

    For m lists with n products it looks at every entry once, and then it sorts: n log n.
    """
    points: dict[str, float] = {}
    for ranking in rankings:
        # I count from 1 and not from 0, because people say "first place" and not "place zero".
        for place, product_id in enumerate(ranking, start=1):
            # get(..., 0.0) is for a product that I see for the first time. A product that is in
            # only one list stays in the game, it just collects fewer points.
            points[product_id] = points.get(product_id, 0.0) + 1 / (SOFTNESS + place)
    # The minus puts the most points first. If two products are equal, the ID decides. Without this
    # second rule, the order of the lists would decide, and the same shop could look different.
    return sorted(points, key=lambda product_id: (-points[product_id], product_id))
