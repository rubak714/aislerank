"""Draw rankings as shelves: one box for each product, best place on the left.

A table of numbers makes people tired. A shelf with ten coloured boxes shows the same thing at one
glance. This file writes the picture as SVG, which is a drawing made of text: "put a box here, with
this colour and this letter".
"""

from html import escape

# Colour and letter both carry the judgement, so nobody has to rely on colour alone.
COLOURS = {"E": "#0F766E", "S": "#B45309", "C": "#6D28D9", "I": "#BE123C"}
MEANINGS = {"E": "exact", "S": "substitute", "C": "complement", "I": "irrelevant"}


def draw(shelves: list[tuple[str, list[tuple[str, list[str]]]]]) -> str:
    """shelves: a query with the judgements of each ranker, in the order the ranker put them."""
    # More searches need a taller picture.
    height = 70 + sum(50 + 62 * len(rankers) for _, rankers in shelves)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" role="img" '
        'font-family="Segoe UI, Helvetica, Arial, sans-serif">',
        "<title>The first ten products of each ranker, as shelves</title>",
        f'<rect width="960" height="{height}" rx="14" fill="#FBF6EC" stroke="#D6C3A0"/>',
    ]
    y = 44
    for query, rankers in shelves:
        parts.append(
            f'<text x="30" y="{y}" font-size="20" font-weight="700" fill="#3F2E16">'
            f"“{escape(query)}”</text>"
        )
        y += 20
        for name, labels in rankers:
            parts.append(
                f'<text x="30" y="{y + 28}" font-size="16" fill="#3F2E16">{escape(name)}</text>'
            )
            for place, label in enumerate(labels[:10]):
                # Every box stands 68 steps to the right of the one before.
                x = 250 + place * 68
                parts.append(
                    f'<rect x="{x}" y="{y}" width="60" height="42" rx="5" fill="{COLOURS[label]}"/>'
                    f'<text x="{x + 30}" y="{y + 28}" font-size="19" font-weight="700" fill="#fff" '
                    f'text-anchor="middle">{label}</text>'
                )
            parts.append(
                f'<rect x="244" y="{y + 44}" width="684" height="6" rx="2" fill="#A67C45"/>'
            )
            y += 62
        y += 30
    # The small legend at the bottom explains the letters.
    for place, (label, meaning) in enumerate(MEANINGS.items()):
        x = 250 + place * 165
        parts.append(
            f'<rect x="{x}" y="{y - 14}" width="22" height="22" rx="4" fill="{COLOURS[label]}"/>'
            f'<text x="{x + 11}" y="{y + 2}" font-size="13" font-weight="700" fill="#fff" '
            f'text-anchor="middle">{label}</text>'
            f'<text x="{x + 30}" y="{y + 3}" font-size="15" fill="#3F2E16">{meaning}</text>'
        )
    return "\n".join([*parts, "</svg>"]) + "\n"
