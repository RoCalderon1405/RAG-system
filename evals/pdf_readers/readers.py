"""PDF readers under comparison. Each one returns the tables of a page as rows of text.

A row is [label, value, value, ...]; the first row holds the column names.
"""

import re
from pathlib import Path
from typing import Any

Row = list[str]
LEADERS = re.compile(r"\s*\.{2,}\s*$|(?:\s\.)+\s*$")
YEAR = re.compile(r"^20\d\d$")
VALUE = re.compile(r"^(-|-?\$?[\d,]*\.?\d+%?)$")


def clean(text: str | None) -> str:
    text = re.sub(r"\s+", " ", (text or "").replace("–", "-").replace("−", "-")).strip()
    return LEADERS.sub("", text).strip()


class PdfplumberDefault:
    """pdfplumber with its default settings: cells are delimited by drawn lines."""

    package = "pdfplumber"

    def read(self, pdf: Path, page: int) -> tuple[list[Row], str]:
        import pdfplumber

        with pdfplumber.open(pdf) as document:
            source = document.pages[page - 1]
            tables = source.extract_tables()
            text = source.extract_text()
        rows = [[clean(cell) for cell in row] for table in tables for row in table]
        return rows, text


class PdfplumberAligned:
    """pdfplumber word positions plus our own rule: values in a column share their right edge."""

    package = "pdfplumber"

    def read(self, pdf: Path, page: int) -> tuple[list[Row], str]:
        import pdfplumber

        with pdfplumber.open(pdf) as document:
            source = document.pages[page - 1]
            words = source.extract_words(x_tolerance=1.5, y_tolerance=1.5)
            text = source.extract_text()
        lines = _lines(words)
        edges = _column_edges(lines)
        if not edges:
            return [], text
        start = next(i for i, line in enumerate(lines) if _is_data(line, edges))
        header, after = _header(lines[:start], edges)
        rows = [header]
        for line in lines[start - after :]:
            values = _values(line, edges)
            if _is_sentence(line, values, edges):
                values = {}
            # Text to the right of the first value is a note printed over the table.
            limit = min((v["x0"] for v in values.values()), default=float("inf"))
            label = [w["text"] for w in line if w["x0"] < limit]
            cells = [values[i]["text"] if i in values else "" for i in range(len(edges))]
            rows.append([clean(" ".join(label)), *cells])
        return rows, text


class Docling:
    """Docling: a local vision model finds the structure, the text comes from the PDF."""

    package = "docling"

    def __init__(self) -> None:
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import PdfPipelineOptions
        from docling.document_converter import DocumentConverter, PdfFormatOption

        options = PdfPipelineOptions(do_ocr=False)
        self._converter = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
        )

    def read(self, pdf: Path, page: int) -> tuple[list[Row], str]:
        document = self._converter.convert(pdf, page_range=(page, page)).document
        rows: list[Row] = []
        for table in document.tables:
            grid = [[clean(cell.text) for cell in row] for row in table.data.grid]
            heads = 0
            while heads < len(grid) and any(c.column_header for c in table.data.grid[heads]):
                heads += 1
            columns = zip(*grid[:heads], strict=True)
            names = [" ".join(dict.fromkeys(filter(None, column))) for column in columns]
            rows += [names, *grid[heads:]]
        return rows, document.export_to_text()


READERS = {
    "pdfplumber-default": PdfplumberDefault,
    "pdfplumber-aligned": PdfplumberAligned,
    "docling": Docling,
}

Word = dict[str, Any]


def _lines(words: list[Word]) -> list[list[Word]]:
    lines: list[list[Word]] = []
    for word in sorted(words, key=lambda w: w["bottom"]):
        height = word["bottom"] - word["top"]
        if lines and abs(lines[-1][-1]["bottom"] - word["bottom"]) < height * 0.3:
            lines[-1].append(word)
        else:
            lines.append([word])
    return [sorted(line, key=lambda w: w["x0"]) for line in lines]


def _column_edges(lines: list[list[Word]]) -> list[float]:
    """Right edges of the values: shared by three lines, or present in the widest line."""
    found: list[list[float]] = []
    widest: list[float] = []
    for line in lines:
        trailing = []
        for word in reversed(line):
            if not VALUE.match(word["text"]):
                break
            trailing.append(word["x1"])
        if len(trailing) < 2:
            continue
        widest = max(widest, trailing, key=len)
        for edge in trailing:
            group = next((g for g in found if abs(sum(g) / len(g) - edge) < 6), None)
            if group is None:
                found.append([edge])
            else:
                group.append(edge)
    return sorted(
        sum(g) / len(g) for g in found if len(g) >= 3 or any(edge in widest for edge in g)
    )


def _values(line: list[Word], edges: list[float]) -> dict[int, Word]:
    values: dict[int, Word] = {}
    for word in line:
        index = min(range(len(edges)), key=lambda i: abs(edges[i] - word["x1"]))
        if VALUE.match(word["text"]) and abs(edges[index] - word["x1"]) < 8:
            values[index] = word
    return values


def _is_data(line: list[Word], edges: list[float]) -> bool:
    texts = [word["text"] for word in _values(line, edges).values()]
    return sum(text != "-" and not YEAR.match(text) for text in texts) >= 2


def _is_sentence(line: list[Word], values: dict[int, Word], edges: list[float]) -> bool:
    """A footnote can contain numbers: its words run past the first column before any value."""
    first = min((v["x0"] for v in values.values()), default=0.0)
    return any(w["x0"] < first and w["x1"] > edges[0] for w in line)


def _header(lines: list[list[Word]], edges: list[float]) -> tuple[Row, int]:
    """Return the column names and how many lines, counted from the end, follow the header."""
    width = min(b - a for a, b in zip(edges, edges[1:], strict=False))
    names: list[list[str]] = [[] for _ in edges]
    after, below = 0, lines[-1][0]["bottom"] if lines else 0.0
    for back, line in enumerate(reversed(lines)):
        if below - line[0]["bottom"] > 25:  # points: too far away to belong to the table
            break
        below = line[0]["bottom"]
        spans = [s for s in _phrases(line) if s[1] > edges[0] - width]
        # A title that runs from the label area into the columns is not a column name.
        if not spans or spans[0][0] < edges[0] - 2 * width:
            if any(names):
                break
            after = back + 1
            continue
        grouped = len(edges) > 8 and len(spans) < len(edges)
        for i, edge in enumerate(edges):
            if grouped:  # "2025" is centred over its four quarters
                left, right, text = min(
                    spans, key=lambda s: abs((s[0] + s[1]) / 2 - (edge - width / 2))
                )
                names[i].insert(0, text)
            else:
                names[i][:0] = [text for _, right, text in spans if abs(right - edge) < 12]
    # Annual columns are named by their year; the "Year" title above them is sometimes absent.
    joined = [parts[-1] if parts and YEAR.match(parts[-1]) else " ".join(parts) for parts in names]
    return ["", *map(clean, joined)], after


def _phrases(line: list[Word]) -> list[tuple[float, float, str]]:
    groups: list[list[Word]] = []
    for word in line:
        if groups and word["x0"] - groups[-1][-1]["x1"] < 4:
            groups[-1].append(word)
        else:
            groups.append([word])
    return [(g[0]["x0"], g[-1]["x1"], " ".join(w["text"] for w in g)) for g in groups]
