"""An assistant plugs in. It gets help, but it cannot break the rules."""

import asyncio
import json
from pathlib import Path

import pytest
from mcp import Client

from aislerank import mcp_server


@pytest.fixture
def ask(monkeypatch, tmp_path):
    """Call one tool the way an assistant does, through MCP."""
    monkeypatch.setattr(mcp_server, "LOG", tmp_path / "log.jsonl")
    monkeypatch.setattr(mcp_server, "used", [])

    async def call(tool, arguments):
        async with Client(mcp_server.server) as client:
            return await client.call_tool(tool, arguments)

    return lambda tool, **arguments: asyncio.run(call(tool, arguments))


def test_a_search_finds_a_fitting_product(ask):
    found = ask("search_products", query="cordless jump rope", limit=3).structured_content["result"]
    assert len(found) == 3
    assert "rope" in found[0]["product"].lower()


def test_failures_show_what_should_have_been_first(ask):
    cases = ask("look_at_failures").structured_content["result"]
    assert len(cases) == 5
    assert all(case["score"] < 0.5 for case in cases)


def test_a_recipe_with_nothing_changed_gains_nothing(ask):
    result = ask("try_recipe", dials={}).structured_content
    assert result["gain"] == 0
    assert not result["proven"]


def test_a_dial_that_does_not_exist_is_refused_with_a_useful_answer(ask):
    answer = ask("try_recipe", dials={"magic": 1})
    assert answer.is_error
    assert "No such dial: magic" in answer.content[0].text


def test_only_one_recipe_can_be_confirmed_and_it_is_written_down(ask):
    assert not ask("confirm_recipe", dials={"b": 1.0}).is_error
    assert ask("confirm_recipe", dials={"b": 0.9}).is_error
    lines = mcp_server.LOG.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["dials"] for line in lines] == [{"b": 1.0}]


def test_no_tool_mentions_the_locked_test_searches():
    source = Path(mcp_server.__file__).read_text(encoding="utf-8")
    assert "test.parquet" not in source and 'room("test")' not in source
