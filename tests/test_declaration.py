"""The most important promise of this project: nobody can claim handwork without a proof."""

import pytest

from aislerank.declaration import check, items


def test_handwork_without_a_proof_is_refused():
    with pytest.raises(ValueError, match="proof is missing"):
        check({"what": "The index", "rebuilt": "2027-01-10"})
    with pytest.raises(ValueError, match="proof is missing"):
        check({"what": "The index", "rebuilt": "2027-01-10", "proof": "docs/nothing-here.png"})
    check({"what": "The index", "rebuilt": "2027-01-10", "proof": "README.md"})
    check({"what": "The index", "rebuilt": ""})


def test_the_declaration_in_this_repository_is_sound():
    for item in items():
        check(item)
