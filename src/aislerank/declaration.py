"""The customs declaration: what is in this box, and who packed it."""

import tomllib
from pathlib import Path

SOURCE = Path("customs-declaration.toml")


def items() -> list[dict]:
    return tomllib.loads(SOURCE.read_text(encoding="utf-8"))["item"]


def check(item: dict) -> None:
    """A claim about Rubaiya's own work needs a proof that anyone can open."""
    if item.get("rebuilt") and not (item.get("proof") and Path(item["proof"]).exists()):
        raise ValueError(f"“{item['what']}” says it was rebuilt by hand, but its proof is missing")


def table() -> str:
    lines = ["| In the box | Packed by | Rebuilt by my own hands | Proof |", "|---|---|---|---|"]
    for item in items():
        check(item)
        what = f"[{item['what']}]({item['where']})" if "where" in item else item["what"]
        rebuilt = str(item["rebuilt"]) or "not yet" if "rebuilt" in item else ""
        proof = f"[open]({item['proof']})" if item.get("proof") else ""
        lines.append(f"| {what} | {item['packed_by']} | {rebuilt} | {proof} |")
    parts = [item for item in items() if "rebuilt" in item]
    done = sum(bool(item["rebuilt"]) for item in parts)
    lines += ["", f"**Rebuilt by hand so far: {done} of {len(parts)}.**"]
    return "\n".join(lines)
