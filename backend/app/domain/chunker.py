"""Split a report into parents (what the model reads) and children (what the search finds).

Same input, same output: the structure of the report decides the cuts, not a model.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass, replace
from itertools import zip_longest
from typing import Literal

from app.domain.document import Paragraph, Section, Table, TableRow

ChunkType = Literal["text", "table"]

MAX_TOKENS = 500  # starting size of a child; tuned in phase 3
MAX_OVERLAP = 150  # a longer paragraph is not repeated in the next child
MIN_ROWS = 3  # a shorter last piece of a group stays with the previous child
SAME_INDENT = 2  # points
UNITS = re.compile(
    r"\(([^()]*\b(?:dollars|cents|thousands?|millions?|billion|quadrillion|gigawatts|index)\b[^()]*)\)",
    re.IGNORECASE,
)

OWN_MEASURE = re.compile(r"\b(?:index|percent|per|factor)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Child:
    content: str  # repeats its title, headings and columns, so it can be understood alone
    section: str
    units: str  # "" when they are unknown or change from row to row
    first_page: int
    last_page: int


@dataclass(frozen=True)
class Parent:
    chunk_type: ChunkType
    caption: str  # title of the table; "" for text
    content: str
    section: str
    units: str
    first_page: int
    last_page: int
    children: tuple[Child, ...]


@dataclass(frozen=True)
class _PlacedRow:
    headings: tuple[str, ...]  # the subheadings above the row
    line: str  # Markdown


def split_report(sections: Iterable[Section], tables: Iterable[Table]) -> list[Parent]:
    return [split_section(s) for s in sections] + [split_table(t) for t in tables]


def count_tokens(text: str) -> int:
    """Estimate, without the tokenizer of the embedding model."""
    return len(re.findall(r"[^\W\d_]{1,7}|\d{1,3}|[^\w\s]|_", text))


def split_section(section: Section) -> Parent:
    name = " > ".join(filter(None, (section.title, section.subtitle)))

    def child(paragraphs: list[Paragraph]) -> Child:
        content = "\n\n".join([name, *(p.text for p in paragraphs)])
        return Child(content, name, "", paragraphs[0].page, paragraphs[-1].last_page)

    groups: list[list[Paragraph]] = [[]]
    for paragraph in section.paragraphs:
        group = groups[-1]
        if group and count_tokens(child([*group, paragraph]).content) > MAX_TOKENS:
            # Repeating a short last paragraph keeps the thread between two children.
            repeated = group[-1:] if count_tokens(group[-1].text) <= MAX_OVERLAP else []
            groups.append([*repeated, paragraph])
        else:
            group.append(paragraph)
    whole = child(list(section.paragraphs))
    children = tuple(child(group) for group in groups)
    return Parent("text", "", whole.content, name, "", whole.first_page, whole.last_page, children)


def split_table(table: Table) -> Parent:
    """Cut at every subheading and, when a group is too long, between two rows."""

    def child(headings: tuple[str, ...], lines: list[str]) -> Child:
        section = " > ".join(headings)
        units = _units(table, headings, lines)
        content = _markdown(table, section, lines)
        return Child(content, section, units, table.page, table.page)

    groups: list[tuple[tuple[str, ...], list[str]]] = []
    for row in _place(table.rows):
        if groups and groups[-1][0] == row.headings:
            lines = groups[-1][1]
            if count_tokens(child(row.headings, [*lines, row.line]).content) <= MAX_TOKENS:
                lines.append(row.line)
                continue
        groups.append((row.headings, [row.line]))
    for i in range(len(groups) - 1, 0, -1):
        (headings, lines), (previous, previous_lines) = groups[i], groups[i - 1]
        if headings == previous and len(lines) < MIN_ROWS:
            previous_lines.extend(lines)
            del groups[i]
    every_line = [_line(row.label, row.values) for row in table.rows]
    return Parent(
        "table",
        table.title,
        _markdown(table, "", every_line),
        "",
        _units(table, ()),
        table.page,
        table.page,
        tuple(child(headings, lines) for headings, lines in groups),
    )


def _place(rows: tuple[TableRow, ...]) -> list[_PlacedRow]:
    """Find the subheadings above each row, and the row it is a part of."""
    placed: list[_PlacedRow] = []
    above: list[TableRow] = []  # from the outer level to the inner one
    for row, below in zip_longest(rows, rows[1:]):
        if not row.values and below and below.values and below.indent < row.indent + SAME_INDENT:
            # Some subheadings are not less indented than their rows; move them out.
            row = replace(row, indent=below.indent - 2 * SAME_INDENT)
        while above and row.indent < above[-1].indent + SAME_INDENT:
            above.pop()
        if row.values:
            headings = tuple(r.label for r in above if not r.values)
            whole = above[-1].label if above and above[-1].values else ""
            label = " > ".join(filter(None, (whole, row.label)))
            placed.append(_PlacedRow(headings, _line(label, row.values)))
        above.append(row)
    return placed


def _units(table: Table, headings: tuple[str, ...], lines: Iterable[str] = ()) -> str:
    """The nearest ones: the inner subheading first, then the title."""
    for text in reversed(headings):
        if found := UNITS.findall(text):
            return str(found[-1])
    # A row that states its own measure (a price index in a table of barrels) overrules the title.
    if any(UNITS.search(line) or OWN_MEASURE.search(line) for line in lines):
        return ""
    found = UNITS.findall(f"({table.subtitle}) {table.title}")
    return str(found[-1]) if found else ""


def _markdown(table: Table, section: str, lines: list[str]) -> str:
    units = _units(table, ())
    shown = "" if units in table.title else units  # some tables print them under the title
    context = [text for text in (table.title, shown, section) if text]
    header = [_line("", table.columns), "|-" * (len(table.columns) + 1) + "|"]
    return "\n".join([*context, "", *header, *lines])


def _line(label: str, values: tuple[str, ...]) -> str:
    return "| " + " | ".join((label, *values)) + " |"
