"""An MCP server: five tools that an AI assistant may use.

Problem: every AI assistant would need its own adapter to work with this project.
MCP (Model Context Protocol) is like a wall socket. Every lamp fits, no matter who built it. An
assistant that speaks MCP, such as Claude, VS Code or the agent of this project, can plug in here.

    python -m aislerank.mcp_server

The program then waits quietly for an assistant. That is normal, it is not stuck.

The rules are in the code and not in a polite request, because an assistant can forget a request:
- Trying is free, but only with practice searches.
- Only one recipe per start can be confirmed, and every confirmation is written into a log.
- There is no tool for the final test searches.
- No tool changes the search itself. That stays my decision.

Related: workbench.py measures the recipes, agent.py is one user of this server.
To test it: pytest tests/test_mcp_server.py
"""

import json
from dataclasses import asdict
from datetime import date
from functools import cache
from pathlib import Path
from typing import Any

import pandas as pd
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from aislerank.evaluate import REPORT, by_score
from aislerank.keyword import KeywordIndex
from aislerank.metrics import ndcg
from aislerank.workbench import LIMITS, Recipe, Room, TunedIndex, recipe

LOG = Path("reports/confirmations.jsonl")
MEANING = {"E": "exact", "S": "substitute", "C": "complement", "I": "irrelevant"}

server = MCPServer("aislerank")
used = []  # the recipe that was already confirmed since the start


def read(dials: dict) -> Recipe:
    """A wrong dial gets an answer that helps. Any other error stays a closed door."""
    try:
        return recipe(dials)
    except ValueError as error:
        raise ToolError(str(error)) from error


@cache
def room(name: str) -> Room:
    """Setting up a room takes a second, so it happens once."""
    return Room(pd.read_parquet(f"data/{name}.parquet"))


@cache
def catalogue() -> tuple[dict[str, str], KeywordIndex]:
    pairs = pd.read_parquet("data/validation.parquet")
    products = dict(zip(pairs.product_id, pairs.text, strict=True))
    return products, KeywordIndex(products)


@server.tool()
def search_products(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Search 19,000 real products by keywords. Returns the best matches, best first."""
    products, index = catalogue()
    ids = list(products)
    scores = dict(zip(ids, index.score(query, ids), strict=True))
    best = by_score(ids, list(scores.values()))[: max(1, min(limit, 20))]
    return [
        {"product_id": pid, "product": products[pid], "score": round(scores[pid], 2)}
        for pid in best
        if scores[pid] > 0
    ]


@server.tool()
def read_shift_report() -> dict[str, Any]:
    """The measured scores of all search methods on the 1,000 validation searches."""
    return json.loads(REPORT.read_text(encoding="utf-8"))


@server.tool()
def look_at_failures(skip: int = 0) -> list[dict[str, Any]]:
    """Five practice searches that today's keyword machine sorts badly, the worst first.
    Shows the product it put first and the best product it should have put first.
    Use skip=5, 10, ... to see more."""
    here = room("practice")
    index = TunedIndex(here.products, Recipe())
    cases = []
    for query_id in here.today.sort_values(kind="stable").index[max(0, skip) :]:
        group = here.pairs[here.pairs.query_id == query_id]
        label = dict(zip(group.product_id, group.label, strict=True))
        # Without an exact product, no machine could do well. There is nothing to learn from it.
        if "E" not in label.values():
            continue
        query, ids = group["query"].iloc[0], group.product_id.tolist()
        ranking = by_score(ids, index.score(query, ids))
        missed = next(pid for pid in ranking if label[pid] == "E")
        cases.append(
            {
                "search": query,
                "score": round(ndcg([label[pid] for pid in ranking]), 2),
                "came_first": here.products[ranking[0]][:120],
                "which_is": MEANING[label[ranking[0]]],
                "should_be_first": here.products[missed][:120],
            }
        )
        if len(cases) == 5:
            break
    return cases


@server.tool()
def try_recipe(dials: dict[str, float | bool]) -> dict[str, Any]:
    """Turn dials of the keyword machine and measure the result on 1,000 practice searches.
    Dials that are not named keep today's value. "gain" is the change of the average score, "low"
    and "high" are its 95% interval. The result is only proven if "low" is above zero.

    k1 (0 to 5, today 1.5): how quickly repeating a word stops helping.
    b (0 to 1, today 0.75): how much long titles are punished.
    same_word_forms (true or false, today false): "shoe" and "shoes" count as the same word.
    ignore_small_words (true or false, today false): do not listen to "for", "with", "the".
    word_pairs (0 to 3, today 0): bonus if two words stand side by side as in the search.
    coverage (0 to 20, today 0): bonus for the share of the search words a product has.
    numbers (0 to 3, today 0): bonus for equal words with a digit, such as sizes or models.
    unwanted (0 to 20, today 0): minus points for "sugar" in a search "without sugar".
    """
    return {"dials": dials} | room("practice").compare(read(dials))


@server.tool()
def confirm_recipe(dials: dict[str, float | bool]) -> dict[str, Any]:
    """Measure ONE recipe on the 1,000 validation searches. This works only once after each
    start, so try recipes with try_recipe first. The result is written into a log."""
    chosen = read(dials)
    if used:
        raise ToolError("One recipe was already confirmed since the start. No second chance.")
    used.append(chosen)
    result = {"dials": dials} | room("validation").compare(chosen)
    with LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps({"date": date.today().isoformat()} | result) + "\n")
    return result


@server.resource("aislerank://dials")
def dials() -> str:
    """Today's position of every dial, and how far it can be turned."""
    return json.dumps({"today": asdict(Recipe()), "limits": LIMITS}, indent=2)


if __name__ == "__main__":
    server.run()
