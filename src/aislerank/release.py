"""The release check: a new method may only replace the old one if it proved that it is better.

    python -m aislerank.release try trained     # may this method replace the current one?
    python -m aislerank.release back            # something is wrong: return to the one before

Problem: a new model can look nice and still make some searches worse.
Input: the score of every search (reports/scores.csv) and the speed (reports/validation.json).
Output: yes or no, and the list of released methods in models/released.json.

It is like a new goalkeeper in a team. First comes a test. The rules were written down before
anybody saw the result:

1. Better: over all searches, the gain has to be proven. "Could be luck" is a no.
2. No hidden damage: it may not be proven worse for any difficult kind of search.
3. Fast enough: even a slow search is sorted within 100 milliseconds.

Why this way: rules that are written after the result always fit the result. And because the old
method is never deleted, going back takes one command.
Related: evaluate.py writes the scores, web.py shows which method is released.
To test it: pytest tests/test_release.py
"""

import argparse
import json
from pathlib import Path

import pandas as pd

from aislerank.evaluate import REPORT, SCORES, kinds_of
from aislerank.metrics import paired_difference

RELEASED = Path("models/released.json")
LIMIT_MS = 100
FIRST = "keyword"  # the method that needs no model at all


def history() -> list[str]:
    """All released methods, the current one last."""
    return json.loads(RELEASED.read_text(encoding="utf-8")) if RELEASED.exists() else [FIRST]


def inspect(new: pd.Series, old: pd.Series, queries: pd.Series, p95_ms: float) -> dict[str, bool]:
    """The three rules, each with a yes or no."""

    def compare(chosen: pd.Series) -> dict:
        return paired_difference(new[chosen].to_numpy(), old[chosen].to_numpy())

    everything = pd.Series(True, index=new.index)
    kinds = kinds_of(queries)
    return {
        "proven better": compare(everything)["low"] > 0,
        "no kind of search is proven worse": all(
            compare(chosen)["high"] >= 0 for chosen in kinds.values() if chosen.any()
        ),
        f"a slow search stays under {LIMIT_MS} ms": p95_ms <= LIMIT_MS,
    }


def try_out(name: str) -> bool:
    scores = pd.read_csv(SCORES, index_col="query_id")
    validation = pd.read_parquet("data/validation.parquet")
    queries = validation.drop_duplicates("query_id").set_index("query_id")["query"]
    methods = history()
    if name == methods[-1]:
        raise SystemExit(f"{name} is already released")
    slow = json.loads(REPORT.read_text(encoding="utf-8"))["p95_ms"]
    rules = inspect(scores[name], scores[methods[-1]], queries.reindex(scores.index), slow[name])
    print(f"{name} wants the place of {methods[-1]}")
    for rule, passed in rules.items():
        print("✅" if passed else "❌", rule)
    if all(rules.values()):
        RELEASED.write_text(json.dumps([*methods, name]) + "\n", encoding="utf-8")
        print(f"Released. {name} is now in use.")
        return True
    print(f"Refused. {methods[-1]} stays.")
    return False


def back() -> str:
    methods = history()
    if len(methods) == 1:
        raise SystemExit("There is no method before this one")
    RELEASED.write_text(json.dumps(methods[:-1]) + "\n", encoding="utf-8")
    print(f"{methods[-1]} is out, {methods[-2]} is back")
    return methods[-2]


def main() -> None:
    parser = argparse.ArgumentParser(prog="aislerank.release")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("try").add_argument("method", choices=["keyword", "meaning", "trained"])
    actions.add_parser("back")
    asked = parser.parse_args()
    if asked.action == "back":
        back()
    elif not try_out(asked.method):
        # A program that calls this one can see the refusal, too.
        raise SystemExit(1)


if __name__ == "__main__":
    main()
