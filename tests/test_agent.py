"""The agent with a fake model, so the tests need no language model and no internet."""

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from mcp import Client

from aislerank import agent, mcp_server


class FakeModel:
    """Answers with a fixed list of tool calls and remembers what it was told."""

    def __init__(self, calls):
        self.calls, self.told = list(calls), []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, messages, **settings):
        self.told = [message["content"] for message in messages if message["role"] == "tool"]
        calls = None
        if self.calls:
            name, arguments = self.calls.pop(0)
            function = SimpleNamespace(name=name, arguments=arguments)
            calls = [SimpleNamespace(id="1", function=function)]
        message = SimpleNamespace(content="An idea.", tool_calls=calls)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


@pytest.fixture
def run(monkeypatch):
    monkeypatch.setattr(agent, "TRIES", 2)

    async def start(calls):
        model = FakeModel(calls)
        async with Client(mcp_server.server) as client:
            return await agent.agent(client, "fake", model), model

    return lambda *calls: asyncio.run(start(calls))


def turn(**dials):
    return "try_recipe", json.dumps({"dials": dials})


def test_the_agent_stops_after_its_tries(run):
    diary, model = run(turn(b=1.0), turn(b=0.9), turn(b=0.8))
    assert [entry["dials"] for entry in diary] == [{"b": 1.0}, {"b": 0.9}]
    assert len(model.calls) == 1


def test_it_cannot_confirm_a_recipe_by_itself(run):
    diary, model = run(("confirm_recipe", '{"dials": {}}'))
    assert "gain" not in diary[0]
    assert "Not possible" in model.told[0]


def test_nonsense_and_repeated_recipes_cost_no_try(run):
    diary, model = run(turn(magic=1), turn(b=1.0), turn(b=1.0), turn(b=0.9))
    assert sum("gain" in entry for entry in diary) == 2
    assert "No such dial" in diary[0]["refused"]
    assert "already tried" in diary[2]["refused"]


def test_broken_arguments_do_not_break_the_agent(run):
    diary, model = run(("try_recipe", "{oops"), turn(b=1.0))
    assert "Not possible" in diary[0]["refused"]
    assert diary[1]["dials"] == {"b": 1.0}


def test_the_table_in_the_readme_is_the_saved_report():
    report = json.loads(agent.latest().read_text(encoding="utf-8"))
    assert agent.table(report) in Path("README.md").read_text(encoding="utf-8")
