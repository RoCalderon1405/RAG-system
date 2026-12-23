import pytest

from app.domain.document import Table, TableRow
from app.infra.pdf_tables import Word, build_table

pytestmark = pytest.mark.unit

CHAR = 5  # points per character in these made-up pages


def words(*lines: str) -> list[Word]:
    """Turn drawn lines into positioned words, as pdfplumber returns them."""
    found: list[Word] = []
    for number, line in enumerate(lines):
        column = 0
        for text in line.split(" "):
            if text:
                x0, top = column * CHAR, number * 12
                x1, bottom = x0 + len(text) * CHAR, top + 9
                found.append({"text": text, "x0": x0, "x1": x1, "top": top, "bottom": bottom})
            column += len(text) + 1
    return found


def read(*lines: str) -> Table:
    table = build_table(words(*lines), page=7)
    assert table is not None
    return table


PRICES = (
    "Table 2. Energy Prices",
    "                               2025          2026",
    "                              Q1    Q2      Q1    Q2",
    "Crude Oil (dollars per barrel)",
    "Brent Spot .........       75.83 68.01   81.11 102.9",
    "U.S. Imported ......       70.74 64.16   68.95 89.05",
)


def test_reads_title_columns_subheadings_and_rows() -> None:
    table = read(*PRICES)

    assert (table.title, table.page) == ("Table 2. Energy Prices", 7)
    assert table.columns == ("2025 Q1", "2025 Q2", "2026 Q1", "2026 Q2")
    assert table.rows == (
        TableRow("Crude Oil (dollars per barrel)", ()),
        TableRow("Brent Spot", ("75.83", "68.01", "81.11", "102.9")),
        TableRow("U.S. Imported", ("70.74", "64.16", "68.95", "89.05")),
    )


def test_empty_cells_do_not_move_the_values_after_them() -> None:
    table = read(*PRICES, "Propane ............       90.10               88.20")

    assert table.rows[-1] == TableRow("Propane", ("90.10", "", "", "88.20"))


def test_dash_means_no_data_and_is_kept() -> None:
    table = read(*PRICES, "Propane ............       90.10     -       - 88.20")

    assert table.rows[-1] == TableRow("Propane", ("90.10", "-", "-", "88.20"))


def test_footnotes_with_numbers_are_not_rows() -> None:
    table = read(
        *PRICES,
        "(a) The Bureau did not publish 2025",
        "(b) Includes all the plants larger than the limit of 100",
    )

    assert table.rows[-1].label == "U.S. Imported"


def test_note_printed_over_the_table_is_not_part_of_the_name() -> None:
    table = read(*PRICES, "Kuwait .............       25.60 11.46 We only forecast")

    assert table.rows[-1] == TableRow("Kuwait", ("25.60", "11.46", "", ""))


def test_text_around_the_table_is_left_out() -> None:
    table = read("Prices rose in 2025 and 2026", *PRICES, "We expect prices to fall next year")

    assert table.title == "Table 2. Energy Prices"
    assert len(table.rows) == 3


def test_page_without_a_table() -> None:
    assert build_table(words("Prices rose to 95 in 2026", "and then fell"), page=1) is None
    assert build_table([], page=1) is None


def test_chart_with_numbers_is_not_a_table() -> None:
    axis = ("  10    20    30    40", "  11    21    31    41", "  12    22    32    42")

    assert build_table(words(*axis), page=17) is None


@pytest.mark.parametrize(
    ("first", "second", "label"),
    [
        ("Biofuels (c)", "", "Biofuels (c)"),
        ("Coal Production", "(million tons)", "Coal Production (million tons)"),
        ("Gas (dollars per", "thermal unit)", "Gas (dollars per thermal unit)"),
    ],
)
def test_row_name_on_two_lines(first: str, second: str, label: str) -> None:
    table = read(*PRICES, first, f"{second:27}90.10 91.20   92.30 93.40")

    assert len(table.rows) == 4
    assert table.rows[-1] == TableRow(label, ("90.10", "91.20", "92.30", "93.40"))


def test_subheading_on_two_lines() -> None:
    table = read(
        *PRICES, "Countries Other than", "Iran (barrels)", "Output                     90.10 91.20"
    )

    assert table.rows[-2] == TableRow("Countries Other than Iran (barrels)", ())


def test_nested_subheadings_stay_apart() -> None:
    table = read(
        *PRICES, "Gas (per unit)", "Retail Prices", "Industry                   90.10 91.20"
    )

    assert [row.label for row in table.rows[-3:-1]] == ["Gas (per unit)", "Retail Prices"]


def test_rows_keep_their_indent() -> None:
    table = read(*PRICES, "  Propane ..........       90.10 91.20   92.30 93.40")

    assert [row.indent for row in table.rows] == [0, 0, 0, 2 * CHAR]
