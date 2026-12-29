"""Turn Amazon's public shopping searches into three sets that share no search.

Think of school. There are exercises to learn from, a practice test to see how it is going, and the
real exam. Whoever has seen the exam before can get a good grade without learning anything. In
machine learning, this mistake is called data leakage.

Input: Amazon's two public files, about 1.2 GB. Output: three tables. One row is one judged pair:
query_id, query, product_id, text and label.
- train: the exercises. Prepared for milestone 2. No current result uses them.
- validation: the practice test, used for all decisions. It is included in the repository.
- test: the real exam. Prepared and locked until the very end.

Why whole searches are split: if half of the products of a search were in the exercises, the model
would know the other half already.
Related: download.py brings the files, evaluate.py uses the validation set.
To test it: pytest tests/test_data.py
"""

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from aislerank.download import fetch

SIZES = {"train": 5000, "validation": 1000, "test": 2000}
COLUMNS = ["query_id", "query", "product_id", "text", "label"]


def choose_queries(examples: pd.DataFrame, sizes: dict[str, int], seed: int = 7) -> pd.DataFrame:
    """Pick queries, not rows. Validation comes out of Amazon's training part."""
    # The seed makes the shuffling repeatable: same seed, same boxes, on every computer.
    order = np.random.default_rng(seed)
    # Whole searches are shuffled, not single products. Otherwise one half of a search could be in
    # the exercises and the other half in the exam.
    ours = order.permutation(np.sort(examples.query_id[examples.split == "train"].unique()))
    final = order.permutation(np.sort(examples.query_id[examples.split == "test"].unique()))
    # Deal the shuffled searches like cards: first the practice test, then the exercises.
    # The exam comes from the part that Amazon itself reserved for testing.
    end = sizes["validation"] + sizes["train"]
    part = {q: "validation" for q in ours[: sizes["validation"]]}
    part |= {q: "train" for q in ours[sizes["validation"] : end]}
    part |= {q: "test" for q in final[: sizes["test"]]}
    chosen = examples[examples.query_id.isin(part.keys())]
    return chosen.assign(part=chosen.query_id.map(part))


def product_text(products: pd.DataFrame) -> pd.Series:
    """Title, brand and colour. Brand and colour are often missing, titles are not."""
    # A missing brand or colour becomes an empty text. The last line removes double spaces.
    parts = products[["product_title", "product_brand", "product_color"]].fillna("")
    return parts.agg(" ".join, axis=1).str.split().str.join(" ")


def build() -> dict[str, pd.DataFrame]:
    examples = pd.read_parquet(fetch("examples.parquet"))
    # Only the English searches, and only those that Amazon marked as the harder selection.
    examples = examples[(examples.product_locale == "us") & (examples.small_version == 1)]
    chosen = choose_queries(examples, SIZES)
    # The product file is over 1 GB. Reading only the needed rows and columns keeps the memory free.
    products = pq.read_table(
        fetch("products.parquet"),
        columns=["product_id", "product_title", "product_brand", "product_color"],
        filters=[
            ("product_locale", "==", "us"),
            ("product_id", "in", chosen.product_id.unique().tolist()),
        ],
    ).to_pandas()
    products["text"] = product_text(products)
    pairs = chosen.merge(products[["product_id", "text"]], on="product_id", validate="many_to_one")
    pairs = pairs.rename(columns={"esci_label": "label"})
    # Equal scores keep the order of the rows, so that order must not say anything about the labels.
    pairs = pairs.sample(frac=1, random_state=7)
    return {name: pairs.loc[pairs.part == name, COLUMNS].reset_index(drop=True) for name in SIZES}
