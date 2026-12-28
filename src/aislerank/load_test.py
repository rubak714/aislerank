"""The load test: many shoppers search at the same time. Are the answers still quick?

    python -m aislerank.web             # in one window
    python -m aislerank.load_test       # in another window

Problem: a page that is fast for one person can be slow for sixteen.
Input: the real searches of the validation set, sent to the running search page.
Output: reports/load-test.json with the waiting times.

It sends 1, then 4, then 16 shoppers. Everybody searches again as soon as the answer is there.
Why this way: the average hides unlucky shoppers, so the slowest 5% are reported too.
Related: web.py answers the searches.
To test it: start the page and run it. The numbers depend on the computer.
"""

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from itertools import cycle, islice
from pathlib import Path

import numpy as np
import pandas as pd

ADDRESS = "http://localhost:8000/api/search?"
REPORT = Path("reports/load-test.json")
SEARCHES = 400


def wait(query: str) -> float:
    """Milliseconds until the full answer is there."""
    start = time.perf_counter()
    with urllib.request.urlopen(ADDRESS + urllib.parse.urlencode({"q": query})) as answer:
        answer.read()
    return (time.perf_counter() - start) * 1000


def main() -> None:
    queries = pd.read_parquet("data/validation.parquet")["query"].drop_duplicates()
    queries = queries[queries.str.contains(r"\w") & (queries.str.len() <= 200)].tolist()
    wait(queries[0])  # the first search wakes everything up and does not count
    rows = []
    for shoppers in (1, 4, 16):
        start = time.perf_counter()
        with ThreadPoolExecutor(shoppers) as pool:
            waited = list(pool.map(wait, islice(cycle(queries), SEARCHES)))
        rows.append(
            {
                "shoppers": shoppers,
                "searches_per_second": round(SEARCHES / (time.perf_counter() - start), 1),
                "usual_ms": round(float(np.median(waited)), 1),
                "slowest_5_percent_ms": round(float(np.percentile(waited, 95)), 1),
            }
        )
        print(rows[-1], flush=True)
    REPORT.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
