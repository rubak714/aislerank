"""Turn Amazon's public shopping queries into three sets that share no query."""

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from aislerank.download import fetch

SIZES = {"train": 5000, "validation": 1000, "test": 2000}
COLUMNS = ["query_id", "query", "product_id", "text", "label"]


def choose_queries(examples: pd.DataFrame, sizes: dict[str, int], seed: int = 7) -> pd.DataFrame:
    """Pick queries, not rows. Validation comes out of Amazon's training part."""
    order = np.random.default_rng(seed)
    ours = order.permutation(np.sort(examples.query_id[examples.split == "train"].unique()))
    final = order.permutation(np.sort(examples.query_id[examples.split == "test"].unique()))
    end = sizes["validation"] + sizes["train"]
    part = {q: "validation" for q in ours[: sizes["validation"]]}
    part |= {q: "train" for q in ours[sizes["validation"] : end]}
    part |= {q: "test" for q in final[: sizes["test"]]}
    chosen = examples[examples.query_id.isin(part.keys())]
    return chosen.assign(part=chosen.query_id.map(part))


def product_text(products: pd.DataFrame) -> pd.Series:
    """Title, brand and colour. Brand and colour are often missing, titles are not."""
    parts = products[["product_title", "product_brand", "product_color"]].fillna("")
    return parts.agg(" ".join, axis=1).str.split().str.join(" ")


def build() -> dict[str, pd.DataFrame]:
    examples = pd.read_parquet(fetch("examples.parquet"))
    examples = examples[(examples.product_locale == "us") & (examples.small_version == 1)]
    chosen = choose_queries(examples, SIZES)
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
