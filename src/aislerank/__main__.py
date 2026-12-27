"""python -m aislerank data | evaluate | check | failures | pictures | handsort | declare

This file connects a command with the function that does the work. For example:

    python -m aislerank evaluate

Input: one word on the command line. Output: a report, a picture or a table in the README.
Why one file: every command starts here, so there is one place to look. COMMANDS at the bottom is a
dictionary from the word to its function. A new command needs one more line there.
Related: evaluate.py measures, data.py builds the data, declaration.py checks who made what.
To test it: python -m aislerank check
"""

import argparse
import json
from pathlib import Path

import pandas as pd

from aislerank import data, declaration, handsort, shelf
from aislerank.evaluate import REPORT, by_score, fill, rank_all, save, summarise
from aislerank.keyword import KeywordIndex
from aislerank.meaning import MeaningIndex

# Two searches where the methods disagree. They were picked for the picture, not for the score.
EXAMPLES = ["sunglasses without nose pads", "snack bars without sugar"]


def validation() -> pd.DataFrame:
    return pd.read_parquet("data/validation.parquet")


def build_data() -> None:
    for name, pairs in data.build().items():
        pairs.to_parquet(f"data/{name}.parquet", index=False)
        print(f"{name}: {pairs.query_id.nunique():,} queries, {len(pairs):,} judged products")


def evaluate() -> None:
    results, slowest = rank_all(validation())
    report = summarise(results, slowest)
    save(results, report)
    for name, score in report["rankers"].items():
        print(f"{name:8} {score['ndcg']:.3f}")
    for name, d in report["comparisons"].items():
        print(f"{name}: {d['mean']:+.4f}, between {d['low']:+.4f} and {d['high']:+.4f}")
    slow = {name: f"{value:.1f} ms" for name, value in report["p95_ms"].items()}
    print("\nSlowest 5% of queries take longer than:", slow)


def check() -> None:
    """Repeat the measurement and compare it with the saved report."""
    saved = json.loads(REPORT.read_text(encoding="utf-8"))["rankers"]
    fresh = summarise(*rank_all(validation()))["rankers"]
    if fresh.keys() != saved.keys():
        raise SystemExit("There is a new ranker. Run: python -m aislerank evaluate")
    print("| Ranker | Saved NDCG@10 | Repeated |\n|---|---:|---:|")
    for name in fresh:
        print(f"| {name} | {saved[name]['ndcg']:.3f} | {fresh[name]['ndcg']:.3f} |")
    # Different processors round a little differently, so a tiny difference is fine.
    if any(abs(fresh[name]["ndcg"] - saved[name]["ndcg"]) > 0.002 for name in fresh):
        raise SystemExit("The repeated measurement does not match reports/validation.json")


def failures() -> None:
    results, _ = rank_all(validation())
    # The worst mistake: people called the product irrelevant, and the model put it first.
    wrong = results[(results.ranker == "meaning") & (results.first_label == "I")]
    path = Path("reports/failures.csv")
    sample = wrong.sample(min(30, len(wrong)), random_state=7).sort_values("query")
    sample[["query", "first_text"]].assign(my_reason="").to_csv(path, index=False)
    print(f"{len(wrong)} queries got an irrelevant first product. {len(sample)} are in {path}")


def pictures() -> None:
    """The shelves in the README and the products of the hand sort."""
    pairs = validation()
    keyword = KeywordIndex(dict(zip(pairs.product_id, pairs.text, strict=True)))
    # Only a few searches are drawn, so only their products need a place on the map.
    needed = EXAMPLES + handsort.QUERIES.read_text(encoding="utf-8").splitlines()
    few = pairs[pairs["query"].isin(needed)]
    meaning = MeaningIndex(dict(zip(few.product_id, few.text, strict=True)))
    shelves = []
    for query in EXAMPLES:
        group = few[few["query"] == query]
        ids = group.product_id.tolist()
        label = dict(zip(ids, group.label, strict=True))
        rows = []
        for name, index in {"Keyword search": keyword, "Semantic search": meaning}.items():
            rows.append((name, [label[pid] for pid in by_score(ids, index.score(query, ids))]))
        shelves.append((query, rows))
    Path("docs/assets/shelves.svg").write_text(shelf.draw(shelves), encoding="utf-8")
    # The game is packed only once. With other products, a saved game would no longer fit.
    if not handsort.GAME.exists():
        handsort.save(handsort.build(few, keyword, meaning))
    fill("hand sort", handsort.table())


# From the word that is typed to the function that runs.
COMMANDS = {
    "data": build_data,
    "evaluate": evaluate,
    "check": check,
    "failures": failures,
    "pictures": pictures,
    "handsort": lambda: fill("hand sort", handsort.table()),
    "declare": lambda: fill("declaration", declaration.table()),
}


def main() -> None:
    parser = argparse.ArgumentParser(prog="aislerank")
    parser.add_argument("command", choices=COMMANDS)
    COMMANDS[parser.parse_args().command]()


if __name__ == "__main__":
    main()
