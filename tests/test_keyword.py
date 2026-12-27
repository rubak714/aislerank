"""The keyword index is home-made. To prove that it is right, it must agree with a known library."""

import bm25s
import pytest

from aislerank.keyword import KeywordIndex, words

PRODUCTS = {
    "a": "Wireless headphones with microphone, black",
    "b": "Wired headphones headphones",
    "c": "Office chair, black",
    "d": "Desk lamp 40W",
}


@pytest.mark.parametrize("query", ["wireless headphones", "black", "black black chair", "40w lamp"])
def test_scores_match_an_established_library(query):
    library = bm25s.BM25(k1=1.5, b=0.75)
    library.index([words(text) for text in PRODUCTS.values()], show_progress=False)
    expected = library.get_scores(words(query))
    assert KeywordIndex(PRODUCTS).score(query, list(PRODUCTS)) == pytest.approx(expected, abs=1e-5)


def test_unknown_words_and_empty_queries_score_zero():
    index = KeywordIndex(PRODUCTS)
    assert index.score("zzz", ["a", "b"]) == [0, 0]
    assert index.score("#!", ["a"]) == [0]
