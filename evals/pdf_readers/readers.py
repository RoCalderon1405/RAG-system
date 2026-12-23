"""PDF readers under comparison. Each one returns the tables of a page as rows of text.

A row is [label, value, value, ...]; the first row holds the column names.
"""

import re
from pathlib import Path

Row = list[str]
LEADERS = re.compile(r"\s*\.{2,}\s*$|(?:\s\.)+\s*$")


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
    """The reader used by the application: pdfplumber word positions plus our column rules."""

    package = "pdfplumber"

    def read(self, pdf: Path, page: int) -> tuple[list[Row], str]:
        import pdfplumber

        from app.infra.pdf_tables import read_page

        with pdfplumber.open(pdf) as document:
            source = document.pages[page - 1]
            table, text = read_page(source), source.extract_text()
        if table is None:
            return [], text
        return [["", *table.columns], *([row.label, *row.values] for row in table.rows)], text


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
