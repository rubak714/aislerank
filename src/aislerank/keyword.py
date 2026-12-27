"""Keyword search: an inverted index with BM25 scores, written without a search library."""

import math
import re
from collections import Counter, defaultdict

K1, B = 1.5, 0.75


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


class KeywordIndex:
    def __init__(self, products: dict[str, str]):
        """products: text by product ID."""
        counts = {pid: Counter(words(text)) for pid, text in products.items()}
        lengths = {pid: count.total() for pid, count in counts.items()}
        average = sum(lengths.values()) / len(lengths)
        found_in = defaultdict(dict)
        for pid, count in counts.items():
            for word, times in count.items():
                found_in[word][pid] = times
        # Everything that does not depend on the query is computed here, once.
        self.postings = {}
        for word, places in found_in.items():
            rarity = math.log(1 + (len(products) - len(places) + 0.5) / (len(places) + 0.5))
            self.postings[word] = {
                pid: rarity * times / (times + K1 * (1 - B + B * lengths[pid] / average))
                for pid, times in places.items()
            }

    def score(self, query: str, product_ids: list[str]) -> list[float]:
        lists = [self.postings[word] for word in words(query) if word in self.postings]
        return [sum(places.get(pid, 0.0) for places in lists) for pid in product_ids]
