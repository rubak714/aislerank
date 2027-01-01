"""The lock in front of the final test. These tests never open the locked searches."""

import pytest

from aislerank import final_test


def test_it_does_not_start_without_a_prediction(monkeypatch, tmp_path):
    page = tmp_path / "prediction.md"
    page.write_text("- Date: open")
    monkeypatch.setattr(final_test, "RESULT", tmp_path / "result.json")
    monkeypatch.setattr(final_test, "PREDICTION", page)
    with pytest.raises(SystemExit, match="Not yet"):
        final_test.may_start()


def test_it_cannot_be_repeated(monkeypatch, tmp_path):
    monkeypatch.setattr(final_test, "RESULT", tmp_path / "result.json")
    page = tmp_path / "prediction.md"
    page.write_text("- Date: 5 January 2027")
    monkeypatch.setattr(final_test, "PREDICTION", page)
    final_test.may_start()
    final_test.RESULT.write_text("{}")
    with pytest.raises(SystemExit, match="over"):
        final_test.may_start()
