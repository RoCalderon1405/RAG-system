"""Compare what a reader returned with the reference cells of one table."""

import re
from dataclasses import dataclass, field

from readers import Row, clean


@dataclass
class Score:
    correct: int = 0
    wrong: list[str] = field(default_factory=list)  # another value in that cell
    missing: list[str] = field(default_factory=list)  # row, column or value not found
    no_heading: list[str] = field(default_factory=list)  # section title lost
    no_unit: list[str] = field(default_factory=list)


def score_table(rows: list[Row], page_text: str, reference: dict) -> Score:
    score = Score()
    labelled = _join_split_labels(rows)
    # Title and subtitle only: a unit mentioned elsewhere on the page does not count.
    text, title = clean(page_text).casefold(), clean(reference["title"]).casefold()
    start = text.find(title)
    title_area = text[start : start + len(title) + 60] if start >= 0 else ""
    for cell in reference["cells"]:
        name = f"{cell['section']} | {cell['row']} | {cell['column']}"
        column = _column(rows, cell["column"])
        matches = [
            i for i, (label, row) in enumerate(labelled) if any(row[1:]) and _same_row(label, cell)
        ]
        # Rows can repeat ("World total"): the reference says which one, counted from the top.
        position = cell["occurrence"] - 1
        if column is None or position >= len(matches):
            score.missing.append(f"{name}: no {'column' if column is None else 'row'}")
            continue
        index = matches[position]
        row = labelled[index][1]
        found = clean(row[column]) if column < len(row) else ""
        if found == clean(cell["value"]):
            score.correct += 1
        elif not found:
            score.missing.append(f"{name}: expected {cell['value']}, empty")
        else:
            score.wrong.append(f"{name}: expected {cell['value']}, got {found}")

        above = [label.casefold() for label, _ in labelled[:index]]
        heading = clean(cell["section"].split(" > ")[-1]).casefold()
        if heading and not any(label.startswith(heading) for label in above):
            score.no_heading.append(name)
        unit = clean(cell["unit"]).casefold()
        known = (
            unit in ("none", "percent", "%") or unit in title_area or any(unit in a for a in above)
        )
        if not known and unit not in labelled[index][0].casefold():
            score.no_unit.append(name)
    return score


def _join_split_labels(rows: list[Row]) -> list[tuple[str, Row]]:
    """A row that only starts with its unit takes its name from the line above."""
    joined: list[tuple[str, Row]] = []
    for row in rows:
        label = clean(row[0]) if row else ""
        if label.startswith("(") and any(row[1:]) and joined and not any(joined[-1][1][1:]):
            label = f"{joined[-1][0]} {label}"
        joined.append((label, row))
    return joined


def _column(rows: list[Row], name: str) -> int | None:
    names = [re.sub(r"^Year ", "", clean(cell)) for cell in rows[0]] if rows else []
    return names.index(clean(name)) if clean(name) in names else None


def _same_row(label: str, cell: dict) -> bool:
    name = clean(cell["row"])
    return label in (name, f"{name} ({cell['unit']})")
