"""The README may only show what the project measured and declared."""

import json
import re
from pathlib import Path

import pytest

from aislerank import declaration, evaluate, handsort

README = Path("README.md").read_text(encoding="utf-8")


def test_measured_numbers():
    report = json.loads(Path("reports/validation.json").read_text(encoding="utf-8"))
    assert evaluate.table(report) in README


def test_hand_sort_and_declaration():
    assert handsort.table() in README
    assert declaration.table() in README


def anchors(page: Path) -> set[str]:
    """The jump marks that GitHub makes from headings. Some emojis leave an invisible sign in them."""
    text = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.DOTALL)
    titles = re.findall(r"^#+ (.+)$", text, flags=re.MULTILINE)
    return {re.sub(r"[^\w\- \ufe0f]", "", title.lower()).replace(" ", "-") for title in titles}


@pytest.mark.parametrize("page", [Path("README.md"), *Path("docs").glob("*.md")], ids=str)
def test_links_work(page):
    """Every file has to exist, and every jump mark has to be a heading."""
    links = re.findall(r'(?:\]\(|src="|href=")((?!http)[^)"]+)', page.read_text(encoding="utf-8"))
    assert links
    for link in links:
        name, _, mark = link.partition("#")
        target = page.parent / name if name else page
        assert target.exists(), link
        assert not mark or mark in anchors(target), link


def test_pictures_do_not_depend_on_other_websites():
    """Badges drawn by another website once showed up as broken pictures."""
    pictures = re.findall(r'(?:!\[[^\]]*\]\(|src=")(http[^)"]+)', README)
    assert [link for link in pictures if not link.startswith("https://github.com/")] == []
