"""Look for signs that a table was read wrongly. Nothing is changed: a person reviews them."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from app.domain.document import Table, TableRow

SAME_INDENT = 2  # points


@dataclass(frozen=True)
class TableWarning:
    table: str
    page: int
    row: str
    problem: str


def check_table(table: Table) -> list[TableWarning]:
    warnings: list[TableWarning] = []
    for i, row in enumerate(table.rows):
        if not row.values:
            continue
        problems = [
            *_missing_values(row, table.columns),
            *_wrong_years(row, table.columns),
            *_wrong_total(row, _parts(row, table.rows[i + 1 :]), table.columns),
        ]
        warnings += [TableWarning(table.title, table.page, row.label, p) for p in problems]
    return warnings


def _missing_values(row: TableRow, columns: Sequence[str]) -> list[str]:
    found = sum(value != "" for value in row.values)
    return [] if found == len(columns) else [f"{found} values for {len(columns)} columns"]


def _wrong_years(row: TableRow, columns: Sequence[str]) -> list[str]:
    """A year is the sum of its quarters, or lies between them (an average, or the last one)."""
    cells = dict(zip(columns, row.values, strict=False))
    problems = []
    for year in (column for column in columns if column.isdigit()):
        texts = [cells.get(f"{year} Q{n}", "") for n in range(1, 5)]
        quarters, annual = _numbers(texts), _number(cells.get(year, ""))
        if quarters is None or annual is None:
            continue
        margin = _rounding([*texts, cells[year]])
        between = min(quarters) - margin <= annual <= max(quarters) + margin
        if not between and abs(sum(quarters) - annual) > margin:
            problems.append(f"{year} does not agree with its quarters")
    return problems


def _wrong_total(row: TableRow, parts: list[TableRow], columns: Sequence[str]) -> list[str]:
    """The report does not say which rows are totals: those that add up in most columns are."""
    right, wrong = 0, []
    if len(parts) < 2:
        return []
    for column, total_text, *texts in zip(
        columns, row.values, *(part.values for part in parts), strict=False
    ):
        total, numbers = _number(total_text), _numbers(texts)
        if total is None or numbers is None:
            continue
        if abs(sum(numbers) - total) <= _rounding([total_text, *texts]):
            right += 1
        else:
            wrong.append(column)
    if not wrong or right <= len(wrong):
        return []
    return [f"not the sum of its rows in {', '.join(wrong)}"]


def _parts(row: TableRow, below: Iterable[TableRow]) -> list[TableRow]:
    """The rows one level deeper, down to the next row of the same level."""
    parts: list[TableRow] = []
    for part in below:
        if part.indent < row.indent + SAME_INDENT:
            break
        if not part.values:
            return []  # subheadings split the rows into groups that are not added together
        if not parts or abs(part.indent - parts[0].indent) < SAME_INDENT:
            parts.append(part)
    return parts


def _numbers(texts: Iterable[str]) -> list[Decimal] | None:
    """None when one of them is unknown."""
    numbers = [_number(text) for text in texts]
    known = [number for number in numbers if number is not None]
    return known if len(known) == len(numbers) else None


def _number(text: str) -> Decimal | None:
    try:
        return Decimal(text.replace(",", "").replace("$", "").rstrip("%"))
    except InvalidOperation:  # "" or "-"
        return None


def _rounding(texts: Iterable[str]) -> Decimal:
    """Each printed number can be off by half of its last digit; the errors add up."""
    decimals = (len(text.rstrip("%").partition(".")[2]) for text in texts)
    return sum((Decimal(5).scaleb(-d - 1) for d in decimals), Decimal(0))
