"""Does every dial do what its name says?"""

import pytest

from aislerank.keyword import KeywordIndex
from aislerank.workbench import Recipe, TunedIndex, one_form, recipe

PRODUCTS = {
    "bars": "snack bars with sugar",
    "free": "snack bars sugar free",
    "shoe": "red running shoe size 42",
    "sock": "running sock red size 38",
}


def scores(query, **dials):
    ids = list(PRODUCTS)
    return dict(zip(ids, TunedIndex(PRODUCTS, recipe(dials)).score(query, ids), strict=True))


@pytest.mark.parametrize("query", ["snack bars without sugar", "red shoe", "nothing fits"])
def test_with_all_dials_at_zero_it_is_exactly_todays_machine(query):
    ids = list(PRODUCTS)
    assert list(scores(query).values()) == pytest.approx(KeywordIndex(PRODUCTS).score(query, ids))


def test_without_sugar_pushes_sugar_back_but_not_sugar_free():
    result = scores("snack bars without sugar", unwanted=5)
    assert result["free"] > result["bars"]


def test_shoes_finds_shoe():
    assert scores("shoes")["shoe"] == 0
    assert scores("shoes", same_word_forms=True)["shoe"] > 0
    assert [one_form(w) for w in ["batteries", "glass", "bus"]] == ["battery", "glass", "bus"]


def test_bonus_for_neighbours_numbers_and_complete_matches():
    assert scores("running shoe", word_pairs=1)["shoe"] > scores("running shoe")["shoe"]
    assert scores("size 42", numbers=1)["shoe"] > scores("size 42")["shoe"]
    half = scores("red shoe", coverage=10)["sock"] - scores("red shoe")["sock"]
    assert half == pytest.approx(5)


def test_a_search_of_only_small_words_still_works():
    assert scores("with", ignore_small_words=True)["bars"] > 0


@pytest.mark.parametrize("dials", [{"b": 2}, {"b": True}, {"same_word_forms": 1}, {"magic": 1}])
def test_dials_cannot_be_turned_too_far(dials):
    with pytest.raises(ValueError):
        recipe(dials)


def test_no_dial_means_todays_machine():
    assert recipe({}) == Recipe()
