import pytest

from app.domain.chunker import MAX_TOKENS, count_tokens, split_report, split_section, split_table
from app.domain.document import Paragraph, Section, Table, TableRow

pytestmark = pytest.mark.unit


def table(*rows: TableRow, title: str = "Table 2. Energy Prices", subtitle: str = "") -> Table:
    return Table(title, subtitle, 33, ("2025", "2026"), rows)


def row(label: str, indent: float) -> TableRow:
    return TableRow(label, ("1.10", "2.20"), indent)


FUELS = TableRow("U.S. Liquid Fuels (dollars per gallon)", (), 20)
RETAIL = TableRow("Retail Prices", (), 28)
PROSE = "word " * 100


def test_a_child_repeats_its_title_headings_units_and_columns() -> None:
    [child] = split_table(table(FUELS, RETAIL, row("Gasoline", 36))).children
    assert child.content == (
        "Table 2. Energy Prices\n"
        "U.S. Liquid Fuels (dollars per gallon) > Retail Prices\n\n"
        "|  | 2025 | 2026 |\n"
        "|-|-|-|\n"
        "| Gasoline | 1.10 | 2.20 |"
    )
    assert (child.units, child.first_page, child.last_page) == ("dollars per gallon", 33, 33)


def test_an_inner_subheading_ends_when_the_indent_goes_back() -> None:
    rows = (FUELS, RETAIL, row("Gasoline", 36), row("Crude", 28), TableRow("Weather", (), 20))
    children = split_table(table(*rows, row("Degree days", 28))).children
    assert [child.section for child in children] == [
        "U.S. Liquid Fuels (dollars per gallon) > Retail Prices",
        "U.S. Liquid Fuels (dollars per gallon)",
        "Weather",
    ]
    assert children[-1].units == ""


def test_a_deeper_row_names_the_row_it_is_a_part_of() -> None:
    [child] = split_table(table(row("Total", 20), row("Coal", 28), row("Gas", 28))).children
    assert "| Total > Coal |" in child.content
    assert "| Total > Gas |" in child.content


def test_rows_as_indented_as_their_subheading_keep_it() -> None:
    children = split_table(table(FUELS, row("Gasoline", 20), row("Diesel", 20))).children
    assert [child.section for child in children] == ["U.S. Liquid Fuels (dollars per gallon)"]


def test_units_printed_under_the_title_are_kept() -> None:
    [child] = split_table(table(row("Iraq", 20), subtitle="thousand barrels per day")).children
    assert child.units == "thousand barrels per day"
    assert "thousand barrels per day" in child.content


def test_a_row_with_its_own_measure_does_not_take_the_units_of_the_title() -> None:
    title = "Table 3e. Consumption (million barrels per day)"
    gdp = TableRow("Real gross domestic product", (), 20)
    rows = (row("World", 20), gdp, row("World index, 2015 = 100", 28))
    children = split_table(table(*rows, title=title)).children
    assert [child.units for child in children] == ["million barrels per day", ""]


def test_a_long_group_is_cut_between_rows_and_loses_none() -> None:
    rows = [row(f"Region {i}", 28) for i in range(100)]
    parent = split_table(table(FUELS, *rows))
    assert len(parent.children) > 1
    assert all(count_tokens(child.content) <= MAX_TOKENS for child in parent.children)
    assert all("dollars per gallon" in child.content for child in parent.children)
    found = [ln for c in parent.children for ln in c.content.splitlines() if "Region" in ln]
    assert found == [f"| Region {i} | 1.10 | 2.20 |" for i in range(100)]


def test_the_last_one_or_two_rows_of_a_cut_group_stay_with_the_previous_child() -> None:
    def rows_per_child(total: int) -> list[int]:
        rows = [row(f"Region {i:02}", 28) for i in range(total)]
        children = split_table(table(FUELS, *rows)).children
        return [child.content.count("Region") for child in children]

    full, rest = next(sizes for n in range(1, 99) if len(sizes := rows_per_child(n)) == 2)
    assert rest == 3
    assert rows_per_child(full + 2) == [full + 2]


def test_a_short_group_is_not_joined_to_another_subheading() -> None:
    weather = TableRow("Weather", (), 20)
    children = split_table(table(FUELS, row("Gasoline", 28), weather, row("Days", 28))).children
    assert len(children) == 2


def test_long_text_is_cut_between_paragraphs_with_a_short_overlap() -> None:
    texts = [f"{i} {PROSE}" for i in range(6)]
    paragraphs = tuple(Paragraph(text, 9 + i, 10 + i) for i, text in enumerate(texts))
    first, second, *_ = split_section(Section("Natural Gas", "Prices", paragraphs)).children
    assert first.content == "\n\n".join(["Natural Gas > Prices", *texts[:4]])
    assert second.content.startswith(f"Natural Gas > Prices\n\n{texts[3]}")
    assert (first.first_page, first.last_page) == (9, 13)


def test_a_long_paragraph_is_not_repeated() -> None:
    paragraphs = tuple(Paragraph(f"{i} {PROSE * 3}", 9, 9) for i in range(2))
    children = split_section(Section("Natural Gas", "", paragraphs)).children
    assert [child.content.count(PROSE * 3) for child in children] == [1, 1]


def test_a_report_gives_one_parent_per_section_and_table() -> None:
    section = Section("Natural Gas", "", (Paragraph("Prices fall.", 9, 9),))
    parents = split_report([section], [table(FUELS, row("Gasoline", 28))])
    assert [(p.chunk_type, p.caption) for p in parents] == [
        ("text", ""),
        ("table", "Table 2. Energy Prices"),
    ]
    assert "| U.S. Liquid Fuels (dollars per gallon) |" in parents[1].content
