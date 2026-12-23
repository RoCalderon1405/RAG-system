import pytest

from app.domain.document import Table, TableRow
from app.domain.table_checks import check_table

pytestmark = pytest.mark.unit

QUARTERS = ("2026 Q1", "2026 Q2", "2026 Q3", "2026 Q4", "2026")


def problems(*rows: TableRow, columns: tuple[str, ...] = ("2025", "2026", "2027")) -> list[str]:
    found = check_table(Table("Table 5a. Natural Gas", "", 43, columns, rows))
    return [f"{warning.row}: {warning.problem}" for warning in found]


def row(label: str, *values: str, indent: float = 28) -> TableRow:
    return TableRow(label, values, indent)


def test_a_correct_table_gives_no_warning() -> None:
    rows = (row("Total", "3.0", "5.0", "7.0", indent=20), row("Coal", "1.0", "2.0", "3.0"))
    assert problems(TableRow("Supply", ()), *rows, row("Gas", "2.0", "3.0", "4.0")) == []


@pytest.mark.parametrize("values", [("1.0", "", "3.0"), ("1.0", "3.0")])
def test_a_row_without_one_value_per_column_gives_a_warning(values: tuple[str, ...]) -> None:
    assert problems(row("Coal", *values)) == ["Coal: 2 values for 3 columns"]


@pytest.mark.parametrize(
    "annual",
    ["10.0", "2.5", "4.0", "10.2"],
    ids=["sum", "average", "last quarter", "sum with rounding"],
)
def test_an_annual_value_may_be_a_sum_an_average_or_the_last_quarter(annual: str) -> None:
    assert problems(row("Coal", "1.0", "2.0", "3.0", "4.0", annual), columns=QUARTERS) == []


@pytest.mark.parametrize("annual", ["10.4", "0.2", "4.6"])
def test_an_annual_value_that_does_not_fit_its_quarters_gives_a_warning(annual: str) -> None:
    found = problems(row("Coal", "1.0", "2.0", "3.0", "4.0", annual), columns=QUARTERS)
    assert found == ["Coal: 2026 does not agree with its quarters"]


def test_a_total_that_fails_in_a_few_columns_gives_a_warning() -> None:
    total = row("Total", "3.0", "5.0", "9.0", indent=20)
    parts = (row("Coal", "1.0", "2.0", "3.0"), row("Gas", "2.0", "3.0", "4.0"))
    assert problems(total, *parts) == ["Total: not the sum of its rows in 2027"]


def test_only_the_direct_parts_of_a_total_are_added() -> None:
    coal = (row("Coal", "2", "2", "2"), row("Steam", "8", "8", "8", indent=36))
    total = row("Total", "5", "5", "9", indent=20)
    exports = row("Exports", "9", "9", "9", indent=20)
    found = problems(total, *coal, row("Gas", "3", "3", "3"), exports, row("Oil", "9", "9", "9"))
    assert found == ["Total: not the sum of its rows in 2027"]


def test_one_deeper_row_or_rows_split_by_a_subheading_are_not_a_sum() -> None:
    total = row("Total", "5", "5", "9", indent=20)
    assert problems(total, row("Coal", "5", "5", "5")) == []
    split = (row("Coal", "2", "2", "2"), TableRow("Other", (), 28), row("Gas", "3", "3", "3"))
    assert problems(total, *split) == []


def test_a_row_that_never_adds_up_is_not_a_total() -> None:
    average = row("U.S. average", "2", "3", "4", indent=20)
    assert problems(average, row("East", "1", "2", "3"), row("West", "3", "4", "5")) == []


def test_rounding_is_not_a_warning() -> None:
    total = row("Total", "3.1", "3.0", "2.9", indent=20)
    assert problems(total, row("Coal", "1.0", "1.0", "1.0"), row("Gas", "2.0", "2.0", "2.0")) == []


def test_a_dash_is_an_unknown_number() -> None:
    total = row("Total", "3", "3", "9", indent=20)
    assert problems(total, row("Coal", "1", "1", "-"), row("Gas", "2", "2", "-")) == []
    assert problems(row("Coal", "1", "-", "3", "4", "99"), columns=QUARTERS) == []


def test_prices_and_percentages_are_numbers() -> None:
    values = ("$1,000", "$1,000", "$1,000", "$1,000", "$9,000")
    assert len(problems(row("Income", *values), columns=QUARTERS)) == 1
    assert (
        len(problems(row("Growth", "1.0%", "1.0%", "1.0%", "1.0%", "-2%"), columns=QUARTERS)) == 1
    )
