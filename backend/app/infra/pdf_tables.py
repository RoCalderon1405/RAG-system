"""Column rules for EIA tables (ADR 0003): the values of a column share their right edge.

Distances are in PDF points; 72 points are one inch.
"""

import re
from pathlib import Path
from typing import TypedDict, cast

import pdfplumber
from pdfplumber.page import Page

from app.domain.document import Table, TableRow


class Word(TypedDict):
    text: str
    x0: float  # left edge
    x1: float  # right edge
    top: float
    bottom: float


Line = list[Word]

VALUE = re.compile(r"^(-|-?\$?[\d,]*\.?\d+%?)$")
YEAR = re.compile(r"^20\d\d$")
LEADER = re.compile(r"\.{2,}$")  # the dots between a row name and its first value
EDGE_TOLERANCE = 8
HEADER_TOLERANCE = 12
HEADER_LINE_GAP = 25


def read_tables(path: Path) -> list[Table]:
    """Read every page; blocking, so async callers must run it in a thread."""
    with pdfplumber.open(path) as document:
        tables = [read_page(page) for page in document.pages]
    return [table for table in tables if table]


def read_page(page: Page) -> Table | None:
    words = page.extract_words(x_tolerance=1.5, y_tolerance=1.5)
    return build_table(cast(list[Word], words), page.page_number)


def build_table(words: list[Word], page: int) -> Table | None:
    """Rebuild the table of a page from the position of its words."""
    lines = group_lines(words)
    edges = _column_edges(lines)
    data = [i for i, line in enumerate(lines) if len(_numbers(line, edges)) >= 2]
    if len(edges) < 2 or len(data) < 2:
        return None

    top, bottom, columns, header_label = _header(lines[: data[0]], edges)
    title, subtitle = _title(lines[:top], header_label)
    # Every table has a title and names its columns; the axis numbers of a chart do not.
    if not title or not all(columns):
        return None
    rows = _join_names([_row(line, edges) for line in lines[bottom:]])
    last = max(i for i, row in enumerate(rows) if row.values)
    return Table(title, subtitle, page, columns, tuple(rows[: last + 1]))


def clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text.replace("–", "-").replace("−", "-")).strip()
    return re.sub(r"\s*\.{2,}$|(\s\.)+$", "", text)


def group_lines[W: Word](words: list[W]) -> list[list[W]]:
    lines: list[list[W]] = []
    for word in sorted(words, key=lambda w: w["bottom"]):
        height = word["bottom"] - word["top"]
        if lines and word["bottom"] - lines[-1][-1]["bottom"] < height * 0.3:
            lines[-1].append(word)
        else:
            lines.append([word])
    return [sorted(line, key=lambda w: w["x0"]) for line in lines]


def _column_edges(lines: list[Line]) -> list[float]:
    """Right edges of the values: shared by three lines, or present in the widest line."""
    groups: list[list[float]] = []
    widest: list[float] = []
    for line in lines:
        trailing: list[float] = []
        for word in reversed(line):
            if not VALUE.match(word["text"]):
                break
            trailing.append(word["x1"])
        if len(trailing) < 2:
            continue
        widest = max(widest, trailing, key=len)
        for edge in trailing:
            group = next((g for g in groups if abs(sum(g) / len(g) - edge) < 6), None)
            if group is None:
                groups.append([edge])
            else:
                group.append(edge)
    kept = [g for g in groups if len(g) >= 3 or any(edge in widest for edge in g)]
    return sorted(sum(g) / len(g) for g in kept)


def _values(line: Line, edges: list[float]) -> dict[int, Word]:
    """Assign each value to its column by position, so an empty cell shifts nothing."""
    values: dict[int, Word] = {}
    for word in line:
        index = min(range(len(edges)), key=lambda i: abs(edges[i] - word["x1"]), default=None)
        if index is None or not VALUE.match(word["text"]):
            continue
        if abs(edges[index] - word["x1"]) < EDGE_TOLERANCE:
            values[index] = word
    return {} if _is_sentence(line, values, edges) else values


def _is_sentence(line: Line, values: dict[int, Word], edges: list[float]) -> bool:
    """Footnotes contain numbers, but their words run up to the number or past the first column."""
    if not values:
        return False
    first = min(value["x0"] for value in values.values())
    before = [w for w in line if w["x0"] < first]
    if not before or LEADER.search(before[-1]["text"]):
        return False
    word_gap = 0.6 * (before[-1]["bottom"] - before[-1]["top"])
    return before[-1]["x1"] > edges[0] or first - before[-1]["x1"] < word_gap


def _numbers(line: Line, edges: list[float]) -> list[str]:
    texts = [value["text"] for value in _values(line, edges).values()]
    return [text for text in texts if text != "-" and not YEAR.match(text)]


def _row(line: Line, edges: list[float]) -> TableRow:
    values = _values(line, edges)
    # Text to the right of the first value is a note printed over the table.
    limit = min((v["x0"] for v in values.values()), default=float("inf"))
    label = clean(" ".join(w["text"] for w in line if w["x0"] < limit))
    cells = tuple(values[i]["text"] if i in values else "" for i in range(len(edges)))
    return TableRow(label, cells if values else (), line[0]["x0"])


def _join_names(rows: list[TableRow]) -> list[TableRow]:
    """Join the names and subheadings that are printed on two lines."""
    joined: list[TableRow] = []
    for row in rows:
        above = joined[-1] if joined and not joined[-1].values else None
        if above and _continues(above.label, row):
            label = f"{above.label} {row.label}".strip()
            joined[-1] = TableRow(label, row.values, above.indent)
        else:
            joined.append(row)
    return joined


def _continues(above: str, row: TableRow) -> bool:
    if above.count("(") > above.count(")"):
        return True
    if row.values:
        return row.label == "" or row.label.startswith("(")
    # A subheading that ends in a lowercase word ("... Other than") is not finished.
    last = above.split(" ")[-1]
    return last.isalpha() and last.islower()


def _header(lines: list[Line], edges: list[float]) -> tuple[int, int, tuple[str, ...], str]:
    """Return where the header starts and ends, the column names and the text on their left."""
    width = min(b - a for a, b in zip(edges, edges[1:], strict=False))
    names: list[list[str]] = [[] for _ in edges]
    top = bottom = len(lines)
    label = ""
    below = lines[-1][0]["bottom"] if lines else 0.0
    for i in range(len(lines) - 1, -1, -1):
        if below - lines[i][0]["bottom"] > HEADER_LINE_GAP:
            break
        below = lines[i][0]["bottom"]
        phrases = _phrases(lines[i])
        over = [p for p in phrases if p["x1"] > edges[0] - width]
        # A title that runs from the row names into the columns is not a column name.
        if not over or over[0]["x0"] < edges[0] - 2 * width:
            if any(names):
                break
            bottom = i
            continue
        top = i
        label = " ".join(p["text"] for p in phrases if p not in over) or label
        for column, edge in enumerate(edges):
            names[column][:0] = _names_above(over, edge, width, len(edges))
    # Annual columns are named by their year; the "Year" title above them is sometimes absent.
    joined = [n[-1] if n and YEAR.match(n[-1]) else " ".join(n) for n in names]
    return top, bottom, tuple(clean(name) for name in joined), clean(label)


def _names_above(phrases: list[Word], edge: float, width: float, columns: int) -> list[str]:
    years = all(YEAR.match(p["text"]) or p["text"] == "Year" for p in phrases)
    if years and len(phrases) < columns:  # "2025" is centred over its four quarters
        middle = edge - width / 2
        return [min(phrases, key=lambda p: abs((p["x0"] + p["x1"]) / 2 - middle))["text"]]
    return [p["text"] for p in phrases if abs(p["x1"] - edge) < HEADER_TOLERANCE]


def _phrases(line: Line) -> list[Word]:
    """Join the words that are separated by a normal space."""
    phrases: list[Word] = []
    for word in line:
        gap = 0.6 * (word["bottom"] - word["top"])
        if phrases and word["x0"] - phrases[-1]["x1"] < gap:
            text = f"{phrases[-1]['text']} {word['text']}"
            phrases[-1] = {**phrases[-1], "text": text, "x1": word["x1"]}
        else:
            phrases.append(word.copy())
    return phrases


def _title(lines: list[Line], header_label: str) -> tuple[str, str]:
    """The nearest "Table N." line and the text under it; without one, the header's own label."""
    texts = [clean(" ".join(w["text"] for w in line)) for line in lines]
    for i in range(len(texts) - 1, -1, -1):
        if re.match(r"Table \w+\.? ", texts[i]):
            return texts[i], " ".join(texts[i + 1 :])
    return header_label, ""
