"""Rank the judged products of every query with every ranker and compare the results.

A fair competition has simple rules: everybody gets the same parcels, nobody sees the answers, and
the same inspector gives the points. This file is that competition.

1. rank_all: every machine sorts the products of every search.
2. summarise: calculate the averages, and compare the machines search by search.
3. table and fill: write the result into the README, so no number is ever typed by hand.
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

NAMES = {
    "random": "Random order",
    "keyword": "Keyword search (BM25)",
    "meaning": "Search by meaning (MiniLM, not trained by me)",
    "fused": "Both combined",
}
REPORT = Path("reports/validation.json")
README = Path("README.md")
PICTURE = Path("docs/assets/scoreboard.svg")


def by_score(product_ids: list[str], scores: list[float]) -> list[str]:
    return [pid for _, pid in sorted(zip(scores, product_ids, strict=True), key=lambda x: -x[0])]


def rank_all(pairs: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """One row per query and ranker, and the slowest-5% time of a query in milliseconds."""
    products = dict(zip(pairs.product_id, pairs.text, strict=True))
    indexes = {"keyword": KeywordIndex(products), "meaning": MeaningIndex(products)}
    # Random order takes part too. A machine that cannot beat dice is not worth its electricity.
    dice = random.Random(0)
    rows, seconds = [], {name: [] for name in indexes}
    for query_id, group in pairs.groupby("query_id"):
        query, ids = group["query"].iloc[0], group.product_id.tolist()
        rankings = {"random": dice.sample(ids, len(ids))}
        for name, index in indexes.items():
            # Take the time with a stopwatch. Even a good answer is useless if it comes too late.
            start = time.perf_counter()
            rankings[name] = by_score(ids, index.score(query, ids))
            seconds[name].append(time.perf_counter() - start)
        # The combined ranking is not written yet. Until then, its row simply stays open.
        with suppress(NotImplementedError):
            rankings["fused"] = fuse_rankings([rankings["keyword"], rankings["meaning"]])
        # Only now does the inspector open the envelope with the judgements.
        # No machine has seen them.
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


def table(report: dict) -> str:
    lines = [
        "### 🏅 Who sorted best?",
        "",
        "Higher is better, except in the last column.",
        "",
        "| Ranker | NDCG@10 | MRR@10 | First product is exact | First product is irrelevant |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, label in NAMES.items():
        if name in report["rankers"]:
            r = report["rankers"][name]
            lines.append(
                f"| {label} | {r['ndcg']:.3f} | {r['mrr']:.3f} "
                f"| {r['first_is_exact']:.1%} | {r['first_is_irrelevant']:.1%} |"
            )
        else:
            lines.append(f"| {label} | open | open | open | open |")
    lines += ["", "<br>", "", "### 🍀 Better, or only lucky?", ""]
    lines += ["If the interval includes zero, it may have been luck.", ""]
    lines += ["| Compared | Difference in NDCG@10 | 95% interval | |", "|---|---:|---|---|"]
    for name, d in report["comparisons"].items():
        # The whole range has to be above zero before the word "better" is allowed.
        verdict = "better" if d["low"] > 0 else "worse" if d["high"] < 0 else "not proven"
        lines.append(
            f"| {name.replace(' - ', ' against ')} | {d['mean']:+.3f} "
            f"| {d['low']:+.3f} to {d['high']:+.3f} | {verdict} |"
        )
    lines += ["", "<br>", "", "### 🧗 The difficult searches", ""]
    lines += ["The same score, but only for one kind of search at a time.", ""]
    lines += ["| Kind of query | Queries | Keyword | Meaning |", "|---|---:|---:|---:|"]
    for kind, k in report["kinds"].items():
        lines.append(f"| {kind} | {k['queries']} | {k['keyword']:.3f} | {k['meaning']:.3f} |")
    return "\n".join(lines)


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
