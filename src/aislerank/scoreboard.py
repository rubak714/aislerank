"""Draw the results as a picture, so nobody has to start with a table.

The bars at the top answer "how good is each method?". The lines below answer "or was it luck?",
one for every comparison. A line that touches zero means: this can still be luck.
"""

INK, SOFT, BAR, GREY = "#3F2E16", "#7A6748", "#1D4ED8", "#8A8172"
NAMES = {
    "random": "🎲 Random order",
    "keyword": "🔤 Keyword search",
    "meaning": "🧠 Semantic search",
    "trained": "🎓 Trained model",
    "fused": "🤝 Keyword + semantic",
    "fused_trained": "🤝 Keyword + trained",
}


def draw(report: dict) -> str:
    rankers, comparisons = report["rankers"], report["comparisons"]
    middle = 110 + 54 * len(NAMES)
    height = middle + 120 + 54 * len(comparisons)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" role="img" '
        'font-family="Segoe UI, Helvetica, Arial, sans-serif">',
        "<title>Scores of all methods, and which differences could be luck</title>",
        f'<rect width="960" height="{height}" rx="14" fill="#FBF6EC" stroke="#D6C3A0"/>',
        text(40, 48, "How good is the order? (NDCG@10)", 22, bold=True),
        text(40, 74, "1 would be the best possible order in all 1,000 searches", 16, SOFT),
    ]
    for row, (name, label) in enumerate(NAMES.items()):
        y = 98 + 54 * row
        parts.append(text(40, y + 23, label, 18))
        if name in rankers:
            value = rankers[name]["ndcg"]
            colour = GREY if name == "random" else BAR
            width = value * 540
            parts.append(
                f'<rect x="270" y="{y}" width="{width:.0f}" height="32" rx="4" fill="{colour}"/>'
            )
            parts.append(text(282 + width, y + 23, f"{value:.3f}", 18, bold=True))
        else:
            parts.append(
                f'<rect x="270" y="{y}" width="540" height="32" rx="4" fill="none" '
                f'stroke="{SOFT}" stroke-dasharray="6 6"/>'
            )
            parts.append(text(286, y + 22, "not measured yet", 16, SOFT))
    parts += [
        f'<path d="M40 {middle}H920" stroke="#D6C3A0"/>',
        text(40, middle + 42, "Better, or just lucky?", 22, bold=True),
        text(
            40,
            middle + 68,
            "The dot is the average gain, the line is what is still believable",
            16,
            SOFT,
        ),
    ]
    top, scale = middle + 92, 2600
    parts.append(
        f'<path d="M400 {top}V{height - 26}" stroke="{INK}" stroke-width="2" '
        'stroke-dasharray="4 5"/>'
    )
    for row, (name, d) in enumerate(comparisons.items()):
        y = top + 24 + 54 * row
        low, dot, high = (400 + d[key] * scale for key in ("low", "mean", "high"))
        verdict = (
            "✅ better" if d["low"] > 0 else "❌ worse" if d["high"] < 0 else "🤷 could be luck"
        )
        parts += [
            text(40, y + 6, in_words(name), 18),
            f'<path d="M{low:.0f} {y}H{high:.0f}" stroke="{BAR}" stroke-width="5" '
            'stroke-linecap="round"/>',
            f'<circle cx="{dot:.0f}" cy="{y}" r="9" fill="{BAR}" stroke="#FBF6EC" '
            'stroke-width="2"/>',
            text(max(high, 400) + 24, y + 6, verdict, 17, bold=True),
        ]
    return "\n".join([*parts, "</svg>"]) + "\n"


def in_words(comparison: str) -> str:
    """fused - keyword -> keyword + semantic against keyword"""
    # The short names are for the code. A reader should not have to guess what "fused" means.
    words = {"fused": "both", "fused_trained": "both", "meaning": "semantic"}
    new, old = (words.get(name, name) for name in comparison.split(" - "))
    extra = " (trained)" if comparison.startswith("fused_trained") else ""
    return f"{new}{extra} against {old}"


def text(x: float, y: float, words: str, size: int, colour: str = INK, bold: bool = False) -> str:
    weight = ' font-weight="700"' if bold else ""
    return f'<text x="{x:.0f}" y="{y}" font-size="{size}" fill="{colour}"{weight}>{words}</text>'
