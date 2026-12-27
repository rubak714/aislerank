"""The experiment: every method sorts the same products, and one score judges all of them.

Problem: "The new model feels better" is not a result. A fair comparison needs equal conditions.
Input: judged pairs of search and product (data/validation.parquet).
Output: reports/validation.json, the tables in the README and a picture.

1. rank_all: every method sorts the products of every search.
2. summarise: calculate the averages, and compare the methods search by search.
3. table and fill: write the result into the README, so no number is ever typed by hand.

Why this way: every method has the same function score(query, product_ids). So this file does not
need to know how a method works, and a new method needs only one more entry in rank_all.
Related: keyword.py and meaning.py sort, metrics.py judges, scoreboard.py draws.
To test it: pytest tests/test_evaluate.py
"""

import json
import random
import re
import time
from contextlib import suppress
from pathlib import Path

import numpy as np
import pandas as pd

from aislerank.fusion import fuse_rankings
from aislerank.keyword import KeywordIndex
from aislerank.meaning import MeaningIndex
from aislerank.metrics import ndcg, paired_difference, reciprocal_rank
from aislerank.scoreboard import draw
from aislerank.tables import html

NAMES = {
    "random": "Random order",
    "keyword": "Keyword search (BM25)",
    "meaning": "Semantic search (ready-made MiniLM)",
    "fused": "Both combined (reserved for me)",
}
COLUMN = {"random": "Random", "keyword": "Keyword", "meaning": "Semantic", "fused": "Combined"}
REPORT = Path("reports/validation.json")
README = Path("README.md")
PICTURE = Path("docs/assets/scoreboard.svg")


def by_score(product_ids: list[str], scores: list[float]) -> list[str]:
    return [pid for _, pid in sorted(zip(scores, product_ids, strict=True), key=lambda x: -x[0])]


def rank_all(pairs: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """One row per query and ranker, and the slowest-5% time of a query in milliseconds."""
    products = dict(zip(pairs.product_id, pairs.text, strict=True))
    indexes = {"keyword": KeywordIndex(products), "meaning": MeaningIndex(products)}
    # Random order takes part too. A model that cannot beat dice is not worth its electricity.
    dice = random.Random(0)
    rows, seconds = [], {name: [] for name in indexes}
    for query_id, group in pairs.groupby("query_id"):
        query, ids = group["query"].iloc[0], group.product_id.tolist()
        rankings = {"random": dice.sample(ids, len(ids))}
        for name, index in indexes.items():
            # A good answer is useless if it comes too late. This is only the time for sorting on
            # this computer, not of a website. For the model, it includes reading the search.
            start = time.perf_counter()
            rankings[name] = by_score(ids, index.score(query, ids))
            seconds[name].append(time.perf_counter() - start)
        # The combined ranking is not written yet. Until then, its row simply stays open.
        with suppress(NotImplementedError):
            rankings["fused"] = fuse_rankings([rankings["keyword"], rankings["meaning"]])
        # Only now are the labels used. No method has seen them.
        # A dictionary connects each product ID with its label: {"B01": "E", "B02": "I"}.
        label = dict(zip(ids, group.label, strict=True))
        for name, ranking in rankings.items():
            labels = [label[pid] for pid in ranking]
            rows.append(
                {
                    "query_id": query_id,
                    "query": query,
                    "ranker": name,
                    "ndcg": ndcg(labels),
                    "mrr": reciprocal_rank(labels),
                    "first_label": labels[0],
                    "first_text": products[ranking[0]],
                }
            )
    # The average time hides the unlucky shoppers. So this asks: how long do the slowest 5% wait?
    slow = {name: float(np.percentile(times, 95) * 1000) for name, times in seconds.items()}
    return pd.DataFrame(rows), slow


def summarise(results: pd.DataFrame, slow: dict[str, float]) -> dict:
    scores = results.pivot(index="query_id", columns="ranker", values="ndcg")
    queries = results.drop_duplicates("query_id").set_index("query_id")["query"]
    # One average can hide a weakness. So difficult kinds of searches are also looked at alone.
    kinds = {
        "says without, not or no": queries.map(
            lambda q: bool(re.search(r"\b(without|not|no)\b", q.lower()))
        ),
        "contains a number": queries.str.contains(r"\d"),
        "one or two words": queries.str.split().str.len() <= 2,
        "six or more words": queries.str.split().str.len() >= 6,
    }
    report = {"queries": len(scores), "rankers": {}, "comparisons": {}, "kinds": {}}
    for name, group in results.groupby("ranker"):
        report["rankers"][name] = {
            "ndcg": group.ndcg.mean(),
            "mrr": group.mrr.mean(),
            "first_is_exact": (group.first_label == "E").mean(),
            "first_is_irrelevant": (group.first_label == "I").mean(),
        }
    pairs = [
        ("keyword", "random"),
        ("meaning", "keyword"),
        ("fused", "keyword"),
        ("fused", "meaning"),
    ]
    for new, old in pairs:
        if new in scores:
            report["comparisons"][f"{new} - {old}"] = paired_difference(scores[new], scores[old])
    for kind, chosen in kinds.items():
        part = scores[chosen.reindex(scores.index)]
        report["kinds"][kind] = {"queries": len(part), **part.mean().to_dict()}
    report["p95_ms"] = slow
    return report


def in_words(comparison: str) -> str:
    """meaning - keyword -> Semantic against Keyword"""
    new, old = comparison.split(" - ")
    return f"{COLUMN[new]} against {COLUMN[old].lower()}"


def table(report: dict) -> str:
    scores = []
    for name, label in NAMES.items():
        r = report["rankers"].get(name)
        scores.append(
            [
                label,
                f"{r['ndcg']:.3f}",
                f"{r['mrr']:.3f}",
                f"{r['first_is_exact']:.1%}",
                f"{r['first_is_irrelevant']:.1%}",
            ]
            if r
            else [label, "open", "open", "open", "open"]
        )
    luck = []
    for name, d in report["comparisons"].items():
        # The whole range has to be above zero before the word "better" is allowed.
        verdict = "✅ better" if d["low"] > 0 else "❌ worse" if d["high"] < 0 else "🤷 not proven"
        interval = f"{d['low']:+.3f} to {d['high']:+.3f}"
        luck.append([in_words(name), f"{d['mean']:+.3f}", interval, verdict])
    machines = [name for name in ("keyword", "meaning") if name in report["rankers"]]
    kinds = [
        [kind, str(k["queries"]), *(f"{k[name]:.3f}" for name in machines)]
        for kind, k in report["kinds"].items()
    ]
    share = 480 // len(machines)
    return "\n".join(
        [
            "### 🏅 The scores",
            "",
            "Averages over all searches. Higher is better, except in the last column.",
            "",
            html(
                {
                    "Machine": 320,
                    "NDCG@10": 110,
                    "MRR@10": 110,
                    "First product is right": 150,
                    "First product is wrong": 150,
                },
                scores,
            ),
            "",
            "### 🍀 Better, or only lucky?",
            "",
            "If the range includes zero, it may have been luck.",
            "",
            html(
                {"Compared": 280, "Gain in NDCG@10": 160, "95% interval": 200, "Verdict": 200}, luck
            ),
            "",
            "### 🧗 Difficult kinds of searches",
            "",
            "The same NDCG@10, but only for one kind of search at a time.",
            "",
            html(
                {"Kind of search": 240, "Searches": 120} | {COLUMN[m]: share for m in machines},
                kinds,
            ),
        ]
    )


def fill(section: str, content: str) -> None:
    """Replace the part of the README between two markers."""
    start, end = f"<!-- {section} -->\n", f"\n<!-- /{section} -->"
    readme = README.read_text(encoding="utf-8")
    before, rest = readme.split(start)
    README.write_text(before + start + content + end + rest.split(end)[1], encoding="utf-8")


def save(report: dict) -> None:
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    PICTURE.write_text(draw(report), encoding="utf-8")
    fill("results", table(report))
