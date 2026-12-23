from pathlib import Path

import pytest

from app.domain.document import Paragraph, Section, UnreadableReportError
from app.infra.pdf_text import SizedWord, build_sections, read_sections

pytestmark = pytest.mark.unit


def line(text: str, bottom: float, size: float = 11) -> list[SizedWord]:
    found: list[SizedWord] = []
    x0 = 72.0
    for word in text.split(" "):
        x1 = x0 + len(word) * 5
        top = bottom - size
        found.append({"text": word, "x0": x0, "x1": x1, "top": top, "bottom": bottom, "size": size})
        x0 = x1 + 3
    return found


GAS = line("Natural Gas", 100, 16)
PRICES = line("Gas prices", 125, 14)


def paragraphs(*pages: list[SizedWord]) -> tuple[Paragraph, ...]:
    [section] = build_sections(list(enumerate(pages, start=9)))
    return section.paragraphs


def test_paragraphs_keep_their_section_subsection_and_page() -> None:
    words = GAS + line("Intro.", 115) + PRICES + line("Prices fall", 145) + line("in 2027.", 160)
    assert build_sections([(9, words)]) == [
        Section("Natural Gas", "", (Paragraph("Intro.", 9, 9),)),
        Section("Natural Gas", "Gas prices", (Paragraph("Prices fall in 2027.", 9, 9),)),
    ]


def test_a_wider_gap_or_a_bullet_starts_a_paragraph() -> None:
    words = GAS + line("One.", 125) + line("Two.", 150) + line("• Three.", 165)
    assert [p.text for p in paragraphs(words)] == ["One.", "Two.", "Three."]


def test_a_sentence_cut_by_a_page_cites_both_pages() -> None:
    first = GAS + line("Prices will", 700)
    assert paragraphs(first, line("fall.", 90)) == (Paragraph("Prices will fall.", 9, 10),)


def test_a_finished_sentence_does_not_join_the_next_page() -> None:
    first = GAS + line("Prices fall.", 700)
    second = line("Demand grows.", 90)
    assert paragraphs(first, second) == (
        Paragraph("Prices fall.", 9, 9),
        Paragraph("Demand grows.", 10, 10),
    )


def test_a_sentence_continues_after_a_chart() -> None:
    words = GAS + line("Prices will", 125) + line("chart label", 250, 6.5) + line("fall.", 400)
    assert paragraphs(words) == (Paragraph("Prices will fall.", 9, 9),)


def test_page_dates_captions_tables_and_footers_are_not_prose() -> None:
    words = (
        GAS
        + line("Prices fall.", 125)
        + line("Table a1. Summary", 150)
        + line("Coal 17%", 170, 10)
        + line("Outlook 9", 756, 8)
    )
    next_page = line("December 2026", 49)
    assert paragraphs(words, next_page) == (Paragraph("Prices fall.", 9, 9),)


def test_the_small_2_of_co2_and_a_hyphen_at_the_line_end_are_joined() -> None:
    words = GAS + line("The CO", 125)
    edge = words[-1]["x1"]
    words.append({"text": "2", "x0": edge, "x1": edge + 3, "top": 118, "bottom": 125, "size": 7})
    assert paragraphs(words + line("shut-", 140) + line("ins", 155))[0].text == "The CO2 shut-ins"


def test_a_report_without_sections_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    class Page:
        page_number = 1

        def extract_words(self, **_: object) -> list[SizedWord]:
            return line("Prices fall.", 125, 12)

    class Document:
        pages = (Page(),)

        def __enter__(self) -> "Document":
            return self

        def __exit__(self, *_: object) -> None: ...

    monkeypatch.setattr("app.infra.pdf_text.pdfplumber.open", lambda _: Document())
    with pytest.raises(UnreadableReportError, match="steo.pdf"):
        read_sections(Path("steo.pdf"))
