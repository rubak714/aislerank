"""The final test. It can run only once.

    python -m aislerank.final_test

Problem: all decisions were made with the validation searches. After so many looks at them, the
numbers there are a little too nice, like a test that a class has already seen.
Input: 2,000 searches that were locked away at the start (data/test.parquet).
Output: reports/final-test.json. Whatever comes out stays.

Why this way: the program refuses to start until I have written down what I expect. After a result,
everybody "knew it before". A prediction on paper keeps me honest, and a wrong one teaches me most.
Related: evaluate.py does the same measurement with the validation searches.
To test it: pytest tests/test_final_test.py. These tests never open the locked searches.
"""

import json
from datetime import date
from pathlib import Path

import pandas as pd

from aislerank.evaluate import rank_all, summarise

RESULT = Path("reports/final-test.json")
PREDICTION = Path("docs/my-prediction.md")


def may_start() -> None:
    """Stop here if the test already happened, or if my prediction is missing."""
    if RESULT.exists():
        raise SystemExit("The final test is over. It cannot be repeated.")
    if "Date: open" in PREDICTION.read_text(encoding="utf-8"):
        raise SystemExit(f"Not yet: first write your prediction into {PREDICTION}.")


def main() -> None:
    may_start()
    report = summarise(*rank_all(pd.read_parquet("data/test.parquet")))
    report = {"date": date.today().isoformat()} | report
    RESULT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for name, score in report["rankers"].items():
        print(f"{name:8} {score['ndcg']:.3f}")


if __name__ == "__main__":
    main()
