from typing import Any

import pytest
from scoring import score_table

HEADER = ["", "2025 Q1", "Year 2025"]
ROWS = [
    HEADER,
    ["Production (million barrels per day)", "", ""],
    ["World total", "103.58", "106.29"],
    ["Consumption (million barrels per day)", "", ""],
    ["World total", "102.67", "-"],
]


def reference(**changes: Any) -> dict[str, Any]:
    cell = {
        "section": "Consumption",
        "row": "World total",
        "occurrence": 2,
        "column": "2025 Q1",
        "value": "102.67",
        "unit": "million barrels per day",
    }
    return {"title": "Table 3a. World", "cells": [cell | changes]}


def test_right_value_is_correct() -> None:
    score = score_table(ROWS, "", reference())

    assert (score.correct, score.wrong, score.missing) == (1, [], [])
    assert (score.no_heading, score.no_unit) == ([], [])


def test_value_from_the_other_row_with_the_same_name_is_wrong() -> None:
    rows = [HEADER, ROWS[1], ROWS[4], ROWS[3], ROWS[2]]

    assert len(score_table(rows, "", reference()).wrong) == 1


def test_value_in_the_wrong_column_is_not_correct() -> None:
    rows = [*ROWS[:4], ["World total", "", "102.67"]]

    assert score_table(rows, "", reference()).correct == 0


@pytest.mark.parametrize("rows", [[], ROWS[:3], [["", "Q1", "2025"], *ROWS[1:]]])
def test_lost_table_row_or_column_is_missing(rows: list[list[str]]) -> None:
    assert len(score_table(rows, "", reference()).missing) == 1


def test_unit_must_be_near_the_table() -> None:
    rows = [HEADER, ROWS[2], ["Consumption", "", ""], ROWS[4]]
    far = "Table 3a. World" + " text" * 40 + " million barrels per day"

    assert len(score_table(rows, far, reference()).no_unit) == 1
    near = "Table 3a. World million barrels per day"
    assert score_table(rows, near, reference()).no_unit == []


def test_name_and_unit_on_two_lines_are_one_row() -> None:
    rows = [HEADER, ["Coal", "", ""], ["(short tons)", "118", "451"]]
    cell = reference(section="", row="Coal", occurrence=1, value="118", unit="short tons")

    assert score_table(rows, "", cell).correct == 1
