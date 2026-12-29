"""Is the word "without" really harder for the language model than for keyword search?

    python experiments/without.py        # about 4 minutes, needs data/train.parquet

Problem: the validation set has only 65 searches with "without", "not" or "no". That is too few to
trust. The training searches have 954 of them, and the ready-made model has never seen those either.
Input: data/train.parquet. Build it first with: python -m aislerank data
Output: reports/without.json, with the same number of other searches for comparison.

The trained model takes no part. It practised with these searches, so its score would be unfair.
"""

import json
from pathlib import Path

import pandas as pd

from aislerank.evaluate import by_score, kinds_of
from aislerank.keyword import KeywordIndex
from aislerank.meaning import MeaningIndex
from aislerank.metrics import ndcg, paired_difference


def main() -> None:
    pairs = pd.read_parquet("data/train.parquet")
    queries = pairs.drop_duplicates("query_id").set_index("query_id")["query"]
    with_word = queries[kinds_of(queries)["says without, not or no"]]
    others = queries.drop(with_word.index).sample(len(with_word), random_state=0)
    # Keyword search counts rare words in all products. The model only reads what it has to sort.
    keyword = KeywordIndex(dict(zip(pairs.product_id, pairs.text, strict=True)))
    chosen = pairs[pairs.query_id.isin(with_word.index.union(others.index))]
    meaning = MeaningIndex(dict(zip(chosen.product_id, chosen.text, strict=True)))
    rows = {}
    for query_id, group in chosen.groupby("query_id"):
        ids = group.product_id.tolist()
        label = dict(zip(ids, group.label, strict=True))
        rows[query_id] = [
            ndcg([label[pid] for pid in by_score(ids, index.score(queries[query_id], ids))])
            for index in (keyword, meaning)
        ]
    scores = pd.DataFrame.from_dict(rows, orient="index", columns=["keyword", "meaning"])
    report = {}
    for name, group in {"without, not or no": with_word, "other searches": others}.items():
        part = scores.loc[group.index]
        gain = paired_difference(part["meaning"], part["keyword"])
        report[name] = {"searches": len(part), **part.mean().to_dict(), "meaning - keyword": gain}
        print(name, report[name])
    text = json.dumps(report, indent=2) + "\n"
    Path("reports/without.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
