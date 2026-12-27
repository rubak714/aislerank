"""Nobody may see the exam before the exam. These tests look for ways an answer could leak."""

import pandas as pd
import pytest

from aislerank.data import COLUMNS, choose_queries, product_text


@pytest.fixture
def validation():
    return pd.read_parquet("data/validation.parquet")


def test_no_query_is_in_two_parts_and_test_stays_amazons_test():
    examples = pd.DataFrame(
        {
            "query_id": [q for q in range(40) for _ in range(3)],
            "split": ["train"] * 90 + ["test"] * 30,
        }
    )
    chosen = choose_queries(examples, {"train": 15, "practice": 4, "validation": 5, "test": 6})
    assert chosen.groupby("query_id").part.nunique().max() == 1
    assert chosen.groupby("part").query_id.nunique().to_dict() == {
        "practice": 4,
        "test": 6,
        "train": 15,
        "validation": 5,
    }
    assert set(chosen.split[chosen.part == "test"]) == {"test"}
    assert set(chosen.split[chosen.part != "test"]) == {"train"}
    assert (chosen.groupby("query_id").size() == 3).all()


def test_missing_brand_or_colour_leaves_no_trace_in_the_text():
    products = pd.DataFrame(
        {"product_title": ["Mug  30 oz"], "product_brand": [None], "product_color": ["Red"]}
    )
    assert product_text(products).tolist() == ["Mug 30 oz Red"]


def test_the_included_validation_set_is_sound(validation):
    assert validation.columns.tolist() == COLUMNS
    assert validation.query_id.nunique() == 1000
    assert not validation.duplicated(["query_id", "product_id"]).any()
    assert validation.label.isin(list("ESCI")).all()
    assert validation.text.str.len().min() > 0


def test_the_order_of_the_rows_does_not_give_away_the_labels(validation):
    """Equal scores keep the order of the rows. Sorted labels would then look like a good ranker."""
    place = validation.groupby("query_id").cumcount() / validation.groupby(
        "query_id"
    ).query_id.transform("size")
    means = place.groupby(validation.label).mean()
    assert means["E"] == pytest.approx(means["I"], abs=0.03)
