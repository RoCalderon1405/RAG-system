"""Read the prose of an EIA report: the size of the letters tells headings from paragraphs.

Tables, charts, notes and page footers use other sizes, so they are left out.
"""

import re
from pathlib import Path
from typing import cast

import pdfplumber

from app.domain.document import Paragraph, Section, UnreadableReportError
from app.infra.pdf_tables import Word, clean, group_lines


class SizedWord(Word):
    size: float


TITLE, SUBTITLE, BODY = 16, 14, 11  # points
SIZE_TOLERANCE = 0.3
PAGE_HEADER_BOTTOM = 52  # the edition date is printed above this line, in body size
PARAGRAPH_GAP = 20  # lines of one paragraph are 15 points apart; paragraphs, 25
INTERRUPTION_GAP = 30  # a table or a chart stands between the two lines
BULLET = "•"
TABLE_CAPTION = re.compile(r"Table \w+\. ")
SENTENCE_END = re.compile(r"[.!?:][)\"”]?$")


def read_sections(path: Path) -> list[Section]:
    """Read every page; blocking, so async callers must run it in a thread."""
    pages: list[tuple[int, list[SizedWord]]] = []
    with pdfplumber.open(path) as document:
        for page in document.pages:
            words = page.extract_words(x_tolerance=1.5, y_tolerance=1.5, extra_attrs=["size"])
            pages.append((page.page_number, cast(list[SizedWord], words)))
    sections = build_sections(pages)
    if not sections:
        raise UnreadableReportError(f"No sections found in {path.name}: did its layout change?")
    return sections


def build_sections(pages: list[tuple[int, list[SizedWord]]]) -> list[Section]:
    """Text before the first title (the cover and the legal notice) is left out."""
    sections: list[Section] = []
    title = ""
    for page, words in pages:
        previous: float | None = None  # bottom of the last body line on this page
        for line in group_lines(words):
            size = max(word["size"] for word in line)
            bottom = line[-1]["bottom"]
            text = _join(line)
            if _is(size, TITLE):
                title = text
                sections.append(Section(title, "", ()))
            elif _is(size, SUBTITLE) and title:
                sections.append(Section(title, text, ()))
            elif _is(size, BODY) and sections and _is_prose(text, bottom):
                gap = None if previous is None else bottom - previous
                sections[-1] = _add_line(sections[-1], text, page, gap)
                previous = bottom
    return [section for section in sections if section.paragraphs]


def _is(size: float, expected: int) -> bool:
    return abs(size - expected) < SIZE_TOLERANCE


def _is_prose(text: str, bottom: float) -> bool:
    return bottom > PAGE_HEADER_BOTTOM and not TABLE_CAPTION.match(text)


def _add_line(section: Section, text: str, page: int, gap: float | None) -> Section:
    """Continue the last paragraph or start a new one."""
    done = section.paragraphs
    if not done or text.startswith(BULLET) or _starts_paragraph(done[-1].text, gap):
        new = Paragraph(text.removeprefix(BULLET).strip(), page, page)
        return Section(section.title, section.subtitle, (*done, new))
    last = done[-1]
    space = "" if last.text.endswith("-") else " "  # "shut-" + "ins"
    joined = Paragraph(f"{last.text}{space}{text}", last.page, page)
    return Section(section.title, section.subtitle, (*done[:-1], joined))


def _starts_paragraph(above: str, gap: float | None) -> bool:
    """After a new page, a table or a chart, only an unfinished sentence continues."""
    if gap is None or gap > INTERRUPTION_GAP:
        return bool(SENTENCE_END.search(above))
    return gap > PARAGRAPH_GAP


def _join(line: list[SizedWord]) -> str:
    """Words that touch are one word: the small 2 of "CO2" is a separate word in the PDF."""
    text = line[0]["text"]
    for left, right in zip(line, line[1:], strict=False):
        text += ("" if right["x0"] - left["x1"] < 1 else " ") + right["text"]
    return clean(text.replace("\u2060", ""))  # an invisible character that joins words
