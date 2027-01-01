"""The tests for fuse_rankings().

They are small on purpose, so that I can check each one with a pencil.
"""

from aislerank.fusion import fuse_rankings


def test_good_in_both_lists_beats_best_in_one():
    # tent: 1/62 + 1/62 = 0.0323. lamp: 1/61 + 1/64 = 0.0320. rope: 1/64 + 1/61 = 0.0320.
    keyword = ["lamp", "tent", "sock", "rope"]
    meaning = ["rope", "tent", "cup", "lamp"]
    assert fuse_rankings([keyword, meaning])[0] == "tent"


def test_a_product_in_only_one_list_is_not_lost():
    assert set(fuse_rankings([["a", "b"], ["b", "c"]])) == {"a", "b", "c"}


def test_when_both_agree_nothing_changes():
    assert fuse_rankings([["a", "b", "c"], ["a", "b", "c"]]) == ["a", "b", "c"]


def test_a_tie_has_always_the_same_winner():
    # Both products have one first and one second place, so their points are equal.
    assert fuse_rankings([["b", "a"], ["a", "b"]]) == ["a", "b"]
    assert fuse_rankings([["a", "b"], ["b", "a"]]) == ["a", "b"]


def test_no_lists_give_an_empty_shelf():
    assert fuse_rankings([]) == []
