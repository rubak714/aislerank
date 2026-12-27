"""A workbench with eight settings ("dials") for keyword search.

Problem: keyword search has settings, and nobody knows the best ones before measuring.
Input: a recipe, which is one position of all dials. Output: the gain against today's settings, with
its 95% interval.

Think of a radio. The music is there, but somebody has to turn the dials until it sounds clear.
But turning dials until the score looks good is dangerous: with enough tries, luck wins. So:
- the practice searches are for trying, as often as anybody likes
- the validation searches are for confirming, and one recipe gets one chance

Related: keyword.py is the search itself, agent.py turns the dials, mcp_server.py opens the door.
To test it: pytest tests/test_workbench.py
"""

import re
from dataclasses import dataclass, fields

import numpy as np
import pandas as pd

from aislerank.evaluate import by_score
from aislerank.keyword import KeywordIndex, words
from aislerank.metrics import ndcg, paired_difference

SMALL_WORDS = {"a", "an", "and", "are", "as", "at", "by", "for", "from", "in", "is", "it"} | {
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "with",
}


@dataclass(frozen=True)
class Recipe:
    """The dials. The values here are the keyword search of today."""

    # How quickly repeating a word stops helping, and how much the length of a title matters.
    k1: float = 1.5
    b: float = 0.75
    # Treat "shoe" and "shoes" as the same word.
    same_word_forms: bool = False
    # Do not listen to "for", "with" and "the" in a search.
    ignore_small_words: bool = False
    # Extra points when two words stand next to each other, as in the search.
    word_pairs: float = 0.0
    # Extra points for the share of the search words that a product has.
    coverage: float = 0.0
    # Extra points for equal words with a digit in them, such as a size or a model number.
    numbers: float = 0.0
    # Minus points for "sugar" when somebody searches for "without sugar".
    unwanted: float = 0.0


LIMITS = {
    "k1": (0.0, 5.0),
    "b": (0.0, 1.0),
    "word_pairs": (0.0, 3.0),
    "coverage": (0.0, 20.0),
    "numbers": (0.0, 3.0),
    "unwanted": (0.0, 20.0),
}


def recipe(dials: dict) -> Recipe:
    """Check the dials before anything is measured."""
    known = {field.name for field in fields(Recipe)}
    if unknown := set(dials) - known:
        raise ValueError(f"No such dial: {', '.join(sorted(unknown))}. There are: {sorted(known)}")
    for name, value in dials.items():
        if name not in LIMITS:
            if not isinstance(value, bool):
                raise ValueError(f"{name} is a switch: true or false")
        elif isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"{name} needs a number")
        elif not LIMITS[name][0] <= value <= LIMITS[name][1]:
            raise ValueError(f"{name} goes from {LIMITS[name][0]} to {LIMITS[name][1]}")
    return Recipe(**dials)


def one_form(word: str) -> str:
    """shoes -> shoe, batteries -> battery. Simple rules, so "glass" has to be left alone."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def pairs_of(tokens: list[str]) -> str:
    """red car toy -> red_car car_toy"""
    return " ".join(f"{a}_{b}" for a, b in zip(tokens, tokens[1:], strict=False))


class TunedIndex:
    def __init__(self, products: dict[str, str], dials: Recipe):
        self.dials = dials
        self.tokens = {pid: self.read(text) for pid, text in products.items()}
        joined = {pid: " ".join(tokens) for pid, tokens in self.tokens.items()}
        self.single = KeywordIndex(joined, dials.k1, dials.b)
        self.neighbours = None
        if dials.word_pairs:
            together = {pid: pairs_of(tokens) for pid, tokens in self.tokens.items()}
            self.neighbours = KeywordIndex(together, dials.k1, dials.b)

    def read(self, text: str) -> list[str]:
        return [one_form(w) if self.dials.same_word_forms else w for w in words(text)]

    def score(self, query: str, product_ids: list[str]) -> list[float]:
        d = self.dials
        # Everything after "without" or "no" is not wanted.
        found = re.search(r"\b(?:without|no)\b(.*)", query.lower()) if d.unwanted else None
        unwanted = set(self.read(found[1])) - SMALL_WORDS if found else set()
        wanted = [w for w in self.read(query) if w not in unwanted]
        if d.ignore_small_words:
            # A search like "it" has only small words. Then they have to stay.
            wanted = [w for w in wanted if w not in SMALL_WORDS] or wanted
        total = np.array(self.single.score(" ".join(wanted), product_ids), dtype=float)
        if d.numbers:
            digits = " ".join(w for w in wanted if re.search(r"\d", w))
            total += d.numbers * np.array(self.single.score(digits, product_ids))
        if self.neighbours:
            total += d.word_pairs * np.array(self.neighbours.score(pairs_of(wanted), product_ids))
        for place, pid in enumerate(product_ids):
            has = set(self.tokens[pid])
            if d.coverage and wanted:
                total[place] += d.coverage * len(has & set(wanted)) / len(set(wanted))
            # "Sugar free" and "without sugar" also contain the word sugar, but they are fine.
            if unwanted & has and not has & {"without", "no", "free", "non"}:
                total[place] -= d.unwanted
        return total.tolist()


class Room:
    """A set of judged searches, and the scores of today's settings on them."""

    def __init__(self, pairs: pd.DataFrame):
        self.pairs = pairs
        self.products = dict(zip(pairs.product_id, pairs.text, strict=True))
        self.today = self.scores(Recipe())

    def scores(self, dials: Recipe) -> pd.Series:
        """NDCG@10 of every search."""
        index = TunedIndex(self.products, dials)
        result = {}
        for query_id, group in self.pairs.groupby("query_id"):
            ids = group.product_id.tolist()
            label = dict(zip(ids, group.label, strict=True))
            ranking = by_score(ids, index.score(group["query"].iloc[0], ids))
            result[query_id] = ndcg([label[pid] for pid in ranking])
        return pd.Series(result)

    def compare(self, dials: Recipe) -> dict:
        """The recipe against today's settings, on the same searches."""
        new = self.scores(dials)
        gain = paired_difference(new.to_numpy(), self.today.to_numpy())
        return {
            "searches": len(new),
            "today": round(float(self.today.mean()), 4),
            "recipe": round(float(new.mean()), 4),
            "gain": round(gain["mean"], 4),
            "low": round(gain["low"], 4),
            "high": round(gain["high"], 4),
            "proven": gain["low"] > 0,
        }
