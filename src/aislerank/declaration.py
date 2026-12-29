"""The customs declaration: what is in this box, and who packed it.

When a parcel crosses a border, a form says what is inside and who sent it. This is the form for
this project. It says which parts Claude wrote and which ones I have rebuilt with my own hands.

Everybody can write "I did this". So the form has a rule: no proof, no date.
"""

import tomllib
from pathlib import Path

from aislerank.tables import html

SOURCE = Path("customs-declaration.toml")


def items() -> list[dict]:
    return tomllib.loads(SOURCE.read_text(encoding="utf-8"))["item"]


def check(item: dict) -> None:
    """A claim about Rubaiya's own work needs a proof that anyone can open."""
    # A date without a file that proves it stops the program. This rule is stricter than my mood.
    if item.get("rebuilt") and not (item.get("proof") and Path(item["proof"]).exists()):
        raise ValueError(f"“{item['what']}” says it was rebuilt by hand, but its proof is missing")


def table() -> str:
    rows = []
    for item in items():
        check(item)
        what = f'<a href="{item["where"]}">{item["what"]}</a>' if "where" in item else item["what"]
        rebuilt = str(item["rebuilt"]) or "not yet" if "rebuilt" in item else ""
        proof = f'<a href="{item["proof"]}">open</a>' if item.get("proof") else ""
        rows.append([what, item["packed_by"], rebuilt, proof])
    # Count only the parts that can be rebuilt by hand.
    parts = [item for item in items() if "rebuilt" in item]
    done = sum(bool(item["rebuilt"]) for item in parts)
    columns = {"In the box": 340, "Packed by": 260, "Rebuilt by me": 140, "Proof": 100}
    return f"{html(columns, rows)}\n\n**Rebuilt by hand so far: {done} of {len(parts)}.**"
