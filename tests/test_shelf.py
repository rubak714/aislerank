"""A picture can be broken too. This checks that it opens and has exactly ten places on a shelf."""

from xml.etree import ElementTree

from aislerank.shelf import draw


def test_the_drawing_is_valid_and_shows_only_ten_places():
    svg = draw([("mug <b>", [("Machine", list("ESCI" * 5))])])
    ElementTree.fromstring(svg)
    assert svg.count('width="60"') == 10
