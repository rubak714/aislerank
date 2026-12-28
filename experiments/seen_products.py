"""Did the trained model only remember products that it already saw while practising?

    python experiments/seen_products.py  # a few seconds, needs data/train.parquet

Problem: the training and validation searches are different, but some products appear in both. A
model that only remembers products would look better than it is.
Input: data/train.parquet, data/validation.parquet and reports/scores.csv.
Output: reports/seen-products.json. It repeats the comparison only for searches in which every
product is new for the model.
"""

import json
from pathlib import Path

import pandas as pd

from aislerank.metrics import paired_difference


def main() -> None:
    known = set(pd.read_parquet("data/train.parquet").product_id)
    validation = pd.read_parquet("data/validation.parquet")
    seen = validation.product_id.isin(known).groupby(validation.query_id).mean()
    scores = pd.read_csv("reports/scores.csv", index_col="query_id")
    new = scores.loc[seen.index[seen == 0]]
    report = {
        "share_of_seen_products": validation.drop_duplicates("product_id")
        .product_id.isin(known)
        .mean(),
        "searches_with_only_new_products": len(new),
        **new.mean().to_dict(),
        "trained - meaning": paired_difference(new["trained"], new["meaning"]),
        "trained - keyword": paired_difference(new["trained"], new["keyword"]),
    }
    print(json.dumps(report, indent=2))
    text = json.dumps(report, indent=2) + "\n"
    Path("reports/seen-products.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
