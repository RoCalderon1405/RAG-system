from dataclasses import dataclass, field


@dataclass(frozen=True)
class TableRow:
    label: str
    values: tuple[str, ...]  # one per column, "" when the cell is empty; no values: a subheading
    # Left edge of the label in points: a deeper row belongs to the row above it.
    indent: float = field(default=0.0, compare=False)


@dataclass(frozen=True)
class Table:
    title: str
    subtitle: str  # text between the title and the header; may hold the units
    page: int  # page of the PDF file, starting at 1
    columns: tuple[str, ...]
    rows: tuple[TableRow, ...]


@dataclass(frozen=True)
class Paragraph:
    text: str
    page: int  # page where it starts
    last_page: int


@dataclass(frozen=True)
class Section:
    title: str
    subtitle: str  # "" for the text placed directly under the title
    paragraphs: tuple[Paragraph, ...]


class UnreadableReportError(Exception):
    """The layout of the report is not the one the reader knows."""
