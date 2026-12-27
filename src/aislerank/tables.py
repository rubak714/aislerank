"""Every table in the README has the same width: 840 dots. So the page looks calm and tidy.

GitHub decides the width of a normal Markdown table by itself, and then every table is different.
In an HTML table, I may decide.
"""

from html import escape

WIDTH = 840


def html(columns: dict[str, int], rows: list[list[str]]) -> str:
    """columns: the title and the width of each column. Cells may contain HTML."""
    if sum(columns.values()) != WIDTH:
        raise ValueError(f"The columns are {sum(columns.values())} wide, and not {WIDTH}")
    head = "".join(
        f'<th width="{width}" align="left">{escape(title)}</th>' for title, width in columns.items()
    )
    body = ["<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows]
    return "\n".join(["<table>", f"<tr>{head}</tr>", *body, "</table>"])
