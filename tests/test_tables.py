import pytest

from aislerank.tables import html


def test_every_table_has_the_same_width():
    assert '<th width="600"' in html({"a": 600, "b": 240}, [["x", "y"]])
    with pytest.raises(ValueError, match="840"):
        html({"a": 100}, [])
