"""The hand sort: a person ranks the same products as the machines and gets the same score.

Can a person sort better than a machine? To find out, both get the same ten searches with the same
six products, and the same score. The page in docs/index.html is the game. This file packs its
parcels and later counts my points.
"""

import json
import random
from pathlib import Path

from aislerank.evaluate import by_score
from aislerank.metrics import ndcg
from aislerank.tables import html

GAME = Path("docs/game-data.js")
MY_SORT = Path("docs/my-hand-sort.json")
PREFIX = "const GAME = "
SIZE = 6
# Chosen by reading: short, understandable without special knowledge, and with a real difference.
QUERIES = Path("data/hand-sort-queries.txt")


def build(pairs, keyword, meaning) -> list[dict]:
    dice = random.Random(7)
    rounds = []
    for query in QUERIES.read_text(encoding="utf-8").splitlines():
        group = pairs[pairs["query"] == query]
        label = dict(zip(group.product_id, group.label, strict=True))
        text = dict(zip(group.product_id, group.text, strict=True))
        # One exact and one irrelevant product are always there, the others are drawn.
        ids = [next(pid for pid in label if label[pid] == wanted) for wanted in "EI"]
        ids += dice.sample([pid for pid in label if pid not in ids], SIZE - len(ids))
        dice.shuffle(ids)
        rounds.append(
            {
                "query": query,
                "products": [{"id": p, "text": text[p], "label": label[p]} for p in ids],
                "keyword": by_score(ids, keyword.score(query, ids)),
                "meaning": by_score(ids, meaning.score(query, ids)),
            }
        )
    return rounds


def load() -> list[dict]:
    return json.loads(GAME.read_text(encoding="utf-8").removeprefix(PREFIX).rstrip().rstrip(";"))


def save(rounds: list[dict]) -> None:
    text = PREFIX + json.dumps(rounds, indent=1, ensure_ascii=False) + ";\n"
    GAME.write_text(text, encoding="utf-8")


def score(rounds: list[dict], orders: list[list[str]]) -> dict:
    """Average NDCG, and how often an irrelevant product went to the front."""
    judged = []
    for item, order in zip(rounds, orders, strict=True):
        label = {product["id"]: product["label"] for product in item["products"]}
        # No cheating and no accidents: exactly the products of the game, each one once.
        if sorted(order) != sorted(label):
            raise ValueError(f"The products of “{item['query']}” are not the ones in the game")
        # Replace every product by its letter, in the order it was sorted.
        judged.append([label[pid] for pid in order])
    return {
        "ndcg": sum(ndcg(labels, SIZE) for labels in judged) / len(judged),
        "missorts": sum(labels[0] == "I" for labels in judged),
    }


def table() -> str:
    rounds = load()
    sorters = {
        "🔤 Keyword search": [item["keyword"] for item in rounds],
        "🧠 Semantic search": [item["meaning"] for item in rounds],
    }
    rows = []
    # My row appears only when my saved game is really there.
    if MY_SORT.exists():
        mine = json.loads(MY_SORT.read_text(encoding="utf-8"))
        sorters["📦 Rubaiya, by hand"] = mine["orders"]
    for name, orders in sorters.items():
        result = score(rounds, orders)
        rows.append([name, f"{result['ndcg']:.3f}", f"{result['missorts']} of {len(rounds)}"])
    if not MY_SORT.exists():
        rows.append(["📦 Rubaiya, by hand", "not sorted yet", ""])
    return html({"Sorter": 360, "Score (1 is perfect)": 240, "Wrong product in front": 240}, rows)
