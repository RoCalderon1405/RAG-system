from dataclasses import dataclass


@dataclass(frozen=True)
class TableRow:
    label: str
    values: tuple[str, ...]  # one per column, "" when the cell is empty; no values: a subheading


@dataclass(frozen=True)
class Table:
    title: str
    subtitle: str  # text between the title and the header; may hold the units
    page: int  # page of the PDF file, starting at 1
    columns: tuple[str, ...]
    rows: tuple[TableRow, ...]
