"""An AI agent that looks for better settings of the keyword search.

    python -m aislerank.agent                        # the model runs on my own computer
    python -m aislerank.agent --huggingface MODEL    # the model runs at Hugging Face

Problem: finding good settings needs ideas, patience and many measurements.
Input: the tools of mcp_server.py and a language model. Output: a report in reports/agent.

An agent is a language model that may use tools, look at the result, and decide what to do next.
This one is like a new colleague with good ideas and no patience. So the limits are in the code,
where nobody can talk them away:

1. It may look at mistakes and try recipes. Nothing else.
2. After eight tries, it has to stop.
3. Its best recipe is confirmed once, on searches that it never saw.
4. It never changes the search. I read the report and decide.

Then 20 random searches for settings get eight tries each. Why? If somebody finds a treasure with a
map, the map is only good if people without a map find less. An agent that cannot beat dice is only
a very expensive pair of dice.

For the local model, Ollama has to run. For Hugging Face, a token has to be in the environment
variable HF_TOKEN. A token never belongs into a file of this project.
Related: workbench.py explains the dials.
To test it: pytest tests/test_agent.py, with a fake model that needs no download.
"""

import argparse
import asyncio
import json
import os
import random
import re
import sys
from datetime import date
from pathlib import Path

from huggingface_hub import InferenceClient
from mcp import Client, StdioServerParameters

from aislerank.evaluate import fill
from aislerank.tables import html
from aislerank.workbench import LIMITS

TRIES = 8
ROUNDS = 20  # how often the dice play
TOOLS = ("look_at_failures", "try_recipe")
REPORTS = Path("reports/agent")
LOCAL = "http://localhost:11434/v1"
TASK = f"""You improve the keyword machine of a shop search. You turn dials and measure.

First call look_at_failures and think about why the products are in the wrong order.
Then call try_recipe. You have {TRIES} tries. Work like a good engineer:
- In the first tries, turn only one dial at a time, a different one each time. Only then do you know
  which dial helped.
- In the last tries, combine all the dials that helped, and leave out the ones that did not.
- Never try the same recipe twice.
Before every try, say in one short sentence, not more, what you expect and why."""


async def ask(client: Client, tool: str, arguments: dict) -> tuple[dict | None, str]:
    """The result as data, and the text for the model. Data is None if the counter said no."""
    answer = await client.call_tool(tool, arguments)
    text = "\n".join(part.text for part in answer.content)
    return (None if answer.is_error else answer.structured_content), text


async def agent(client: Client, model: str, brain: InferenceClient) -> list[dict]:
    """Let the model look and try until the tries are used up."""
    tools = [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema,
            },
        }
        for tool in (await client.list_tools()).tools
        if tool.name in TOOLS
    ]
    messages = [
        {"role": "system", "content": TASK},
        {"role": "user", "content": "Start the shift."},
    ]
    diary, tries = [], 0
    # Looking also costs a turn. So a model that only looks and never tries has to stop, too.
    for _ in range(2 * TRIES):
        reply = brain.chat.completions.create(
            model=model, messages=messages, tools=tools, temperature=0, seed=7, max_tokens=600
        )
        said = reply.choices[0].message
        if not said.tool_calls:
            break
        # Only one tool at a time. The next idea should come after the last result.
        call = said.tool_calls[0]
        messages.append(
            {
                "role": "assistant",
                "content": said.content or "",
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                ],
            }
        )
        try:
            arguments = json.loads(call.function.arguments or "{}")
        except json.JSONDecodeError:
            arguments = None
        if call.function.name not in TOOLS or not isinstance(arguments, dict):
            data, text = None, f"Not possible. You can call: {', '.join(TOOLS)}."
        elif any(arguments.get("dials", 0) == old.get("dials") for old in diary):
            data, text = None, "You already tried exactly this recipe. Try something else."
        else:
            data, text = await ask(client, call.function.name, arguments)
        entry = {"said": (said.content or "").strip(), "tool": call.function.name}
        if call.function.name == "try_recipe":
            # A refused recipe was not measured, so it does not cost a try.
            tries += data is not None
            entry |= data or {"refused": text}
            text += f"\n{TRIES - tries} tries left."
        diary.append(entry)
        print(json.dumps(entry), flush=True)
        messages.append({"role": "tool", "tool_call_id": call.id, "content": text})
        if tries == TRIES:
            break
    return diary


async def dice(client: Client, seed: int) -> list[dict]:
    """The same number of tries, but nobody thinks. Every dial is left alone or turned by chance."""
    luck = random.Random(seed)
    diary = []
    for _ in range(TRIES):
        dials = {name: round(luck.uniform(*limit), 2) for name, limit in LIMITS.items()}
        dials |= {name: True for name in ("same_word_forms", "ignore_small_words")}
        dials = {name: value for name, value in dials.items() if luck.random() < 0.5}
        data, _ = await ask(client, "try_recipe", {"dials": dials})
        diary.append({"said": "", "tool": "try_recipe"} | data)
    return diary


async def work(model: str, brain: InferenceClient) -> dict:
    counter = StdioServerParameters(command=sys.executable, args=["-m", "aislerank.mcp_server"])
    async with Client(counter) as client:
        diary = await agent(client, model, brain)
        tried = [entry for entry in diary if "gain" in entry]
        if not tried:
            raise SystemExit("The agent stopped without trying anything. That happens.")
        best = max(tried, key=lambda entry: entry["gain"])
        # The code asks for the confirmation, not the model. So nobody can ask twice.
        confirmation, _ = await ask(client, "confirm_recipe", {"dials": best["dials"]})
        rounds = [await dice(client, seed) for seed in range(ROUNDS)]
    lucky = [max(entry["gain"] for entry in tries) for tries in rounds]
    return {
        "brain": model,
        "date": date.today().isoformat(),
        "diary": diary,
        "best": {key: best[key] for key in ("dials", "gain", "low", "high")},
        "confirmation": confirmation,
        "dice": lucky,
        "better_than_dice": sum(best["gain"] > gain for gain in lucky),
    }


def latest() -> Path:
    """The newest report. The file names start with the date."""
    return sorted(REPORTS.glob("*.json"))[-1]


def in_words(dials: dict) -> str:
    """{"numbers": 1.0, "same_word_forms": True} -> numbers 1.0, same_word_forms on"""
    return ", ".join(
        f"<code>{name}</code> {'on' if value is True else value}" for name, value in dials.items()
    )


def table(report: dict) -> str:
    """The tries of the agent for the README, and how it did against random settings."""
    rows = [
        [
            in_words(entry["dials"]),
            f"{entry['gain']:+.4f}",
            f"{entry['low']:+.4f} to {entry['high']:+.4f}",
            "✅ better"
            if entry["low"] > 0
            else "❌ worse"
            if entry["high"] < 0
            else "🤷 not proven",
        ]
        for entry in report["diary"]
        if "gain" in entry
    ]
    final, dice = report["confirmation"], sorted(report["dice"])
    columns = {"What it tried": 360, "Gain": 110, "95% interval": 210, "Verdict": 160}
    return f"""{html(columns, rows)}

**Confirmed on 1,000 other searches:** from {final["today"]:.3f} to {final["recipe"]:.3f}. That is a
gain of {final["gain"]:+.3f} ({final["low"]:+.3f} to {final["high"]:+.3f}), so it is
{"proven" if final["proven"] else "not proven"}.

**Against random settings:** the agent was better in {report["better_than_dice"]} of {len(dice)}
rounds. Its best gain on the practice searches was {report["best"]["gain"]:+.4f}. Random settings
with the same number of tries reached {dice[0]:+.4f} to {dice[-1]:+.4f}."""


def main() -> None:
    parser = argparse.ArgumentParser(prog="aislerank.agent")
    parser.add_argument("--model", default="qwen3:4b-instruct", help="a model in Ollama")
    parser.add_argument("--huggingface", metavar="MODEL", help="a model at Hugging Face instead")
    asked = parser.parse_args()
    if asked.huggingface:
        name, brain = asked.huggingface, InferenceClient(api_key=os.environ["HF_TOKEN"])
    else:
        name, brain = asked.model, InferenceClient(base_url=LOCAL, api_key="none", timeout=900)
    report = asyncio.run(work(name, brain))
    REPORTS.mkdir(parents=True, exist_ok=True)
    path = REPORTS / f"{report['date']}-{re.sub(r'[^a-z0-9]+', '-', name.lower())}.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    fill("agent", table(report))
    print(f"\nBest recipe: {report['best']['dials']}, practice gain {report['best']['gain']:+.4f}")
    print(f"Confirmed: {report['confirmation']}")
    print(f"Better than the dice in {report['better_than_dice']} of {ROUNDS} rounds. See {path}")


if __name__ == "__main__":
    main()
