"""The lock in front of the final test. These tests never open the locked searches."""

import pytest

from aislerank import final_test


def test_it_does_not_start_while_a_method_is_missing(monkeypatch):
    def missing(rankings):
        raise NotImplementedError

    monkeypatch.setattr(final_test, "fuse_rankings", missing)
    with pytest.raises(SystemExit, match="Not yet"):
        final_test.may_start()


def test_it_cannot_be_repeated(monkeypatch, tmp_path):
    monkeypatch.setattr(final_test, "RESULT", tmp_path / "result.json")
    monkeypatch.setattr(final_test, "fuse_rankings", lambda rankings: rankings[0])
    final_test.may_start()
    final_test.RESULT.write_text("{}")
    with pytest.raises(SystemExit, match="over"):
        final_test.may_start()
