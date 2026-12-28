"""How much quality does the small model file lose, and what does it save?

    python experiments/compressed.py     # about 4 minutes, after python -m aislerank.training

Problem: the trained model stores each number with 4 bytes. With 1 byte, the file is much smaller.
But rounding numbers can cost quality, so both versions sort the same 1,000 validation searches.
Input: the large model in downloads/trained and the small one in models/trained.
Output: reports/compressed.json with the size, the score and the speed of both.
"""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from aislerank.evaluate import by_score
from aislerank.meaning import MeaningIndex
from aislerank.metrics import ndcg, paired_difference
from aislerank.training import BIG, SMALL


def measure(folder: Path, pairs: pd.DataFrame) -> tuple[dict, np.ndarray]:
    start = time.perf_counter()
    index = MeaningIndex(dict(zip(pairs.product_id, pairs.text, strict=True)), folder)
    reading = time.perf_counter() - start
    scores, waited = [], []
    for _, group in pairs.groupby("query_id"):
        ids = group.product_id.tolist()
        start = time.perf_counter()
        ranking = by_score(ids, index.score(group["query"].iloc[0], ids))
        waited.append((time.perf_counter() - start) * 1000)
        label = dict(zip(ids, group.label, strict=True))
        scores.append(ndcg([label[pid] for pid in ranking]))
    row = {
        "megabytes": round((folder / "model.onnx").stat().st_size / 1e6, 1),
        "ndcg": float(np.mean(scores)),
        "seconds_to_read_all_products": round(reading),
        "p95_ms": round(float(np.percentile(waited, 95)), 1),
    }
    return row, np.array(scores)


def main() -> None:
    pairs = pd.read_parquet("data/validation.parquet")
    large, large_scores = measure(BIG, pairs)
    small, small_scores = measure(SMALL, pairs)
    difference = paired_difference(small_scores, large_scores)
    report = {"large": large, "small": small, "small - large": difference}
    print(json.dumps(report, indent=2))
    text = json.dumps(report, indent=2) + "\n"
    Path("reports/compressed.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
