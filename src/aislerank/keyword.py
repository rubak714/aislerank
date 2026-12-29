"""Keyword search: an inverted index with BM25 scores, written without a search library.

Problem: find the products that share words with a search, without reading every product.
Input: the text of every product. Later, a query and some product IDs.
Output: one score for each product ID. Higher means a better match.

Look at the last pages of a school book. There is a list: "whale, pages 12 and 40". Nobody reads
the whole book to find the whale. An inverted index is the same list for products: for every word,
it knows the products that contain it. In Python, this is a dictionary inside a dictionary:
{"whale": {"product 12": 1.7, "product 40": 0.9}}

Not every word is equally useful, so BM25 gives points by three rules:
- A rare word says more than a common one. "Whale" helps more than "the".
- Saying a word twice helps a little. Saying it twenty times does not help twenty times as much.
- In a short title, a word counts more than in an endless one.

Why written by hand: it is the core data structure of search, and worth understanding.
What it cannot do: "shoe" does not find "shoes", and "without" is a word like any other.
Related: evaluate.py compares it with meaning.py.
To test it: pytest tests/test_keyword.py, which compares the scores with the library bm25s.
"""

import math
import re
from collections import Counter, defaultdict

# K1: how quickly repeating a word stops helping. B: how much the length of a title matters.
# Both are common default values. workbench.py can try others.
K1, B = 1.5, 0.75


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


class KeywordIndex:
    def __init__(self, products: dict[str, str], k1: float = K1, b: float = B):
        """products: text by product ID."""
        # Count the words of every product. Counter gives {"red": 2, "shoe": 1}.
        counts = {pid: Counter(words(text)) for pid, text in products.items()}
        lengths = {pid: count.total() for pid, count in counts.items()}
        average = sum(lengths.values()) / len(lengths)
        # Turn the list around: from "product, its words" to "word, its products".
        found_in = defaultdict(dict)
        for pid, count in counts.items():
            for word, times in count.items():
                found_in[word][pid] = times
        # Everything that does not depend on the query is computed here, once.
        self.postings = {}
        for word, places in found_in.items():
            # Few products have the word: high value. Almost all have it: nearly zero.
            rarity = math.log(1 + (len(products) - len(places) + 0.5) / (len(places) + 0.5))
            self.postings[word] = {
                pid: rarity * times / (times + k1 * (1 - b + b * lengths[pid] / average))
                for pid, times in places.items()
            }

    def score(self, query: str, product_ids: list[str]) -> list[float]:
        # Look up only the words of the search. Unknown words are simply skipped.
        lists = [self.postings[word] for word in words(query) if word in self.postings]
        # Add the points of all words. A product without the word gets zero for it.
        return [sum(places.get(pid, 0.0) for places in lists) for pid in product_ids]
