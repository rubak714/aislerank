"""The picture must tell the same story as the numbers."""

import json
from pathlib import Path
from xml.etree import ElementTree

from aislerank.scoreboard import draw

REPORT = json.loads(Path("reports/validation.json").read_text(encoding="utf-8"))


def test_the_picture_in_the_readme_is_up_to_date():
    svg = draw(REPORT)
    ElementTree.fromstring(svg)
    assert Path("docs/assets/scoreboard.svg").read_text(encoding="utf-8") == svg


def test_a_line_that_touches_zero_is_never_called_better():
    lucky = REPORT | {"comparisons": {"new - old": {"low": -0.001, "mean": 0.02, "high": 0.04}}}
    assert "could be luck" in draw(lucky)
    assert "✅" not in draw(lucky)
