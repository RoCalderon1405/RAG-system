# 0003. Read the reports with pdfplumber and our own column rules

- Status: accepted
- Date: 2026-12-22

## Context
Most figures people ask about are in tables, and a number read into the wrong column looks correct.
The reports are digital PDFs with up to 15 value columns per table, few drawn lines, repeated row names and some empty cells.
Ingestion runs on a laptop with 16 GB of memory.

## Options considered
We scored each reader on 200 reference cells from 10 tables of the November and December 2026 editions (`make compare-readers`, reports in `evals/reports/pdf_readers/`).

| Reader | Correct cells | Time per page | Peak memory |
|---|---|---|---|
| pdfplumber 0.11.11, default settings | 0 / 200 | 0.5 s | 87 MB |
| pdfplumber 0.11.11 with our column rules | 200 / 200 | 0.5 s | 81 MB |
| Docling 2.159.1, no OCR, on CPU | 165 / 200 | 43.8 s | 2,366 MB |

1. pdfplumber, default settings: nothing to maintain / it expects drawn cell borders, which these tables do not have.
2. pdfplumber with our column rules: fast, light and easy to inspect / the rules are ours to maintain and fit this table design.
3. Docling: finds table structure without custom rules / it returned no usable cells for the densest table, and it is slow and heavy without a GPU.

## Decision
We chose pdfplumber with our own rules: the values of a column share their right edge, so the position of a number decides its column.
It was the only option above the 95% minimum.

## Consequences
- Easier: reading takes about half a second per page on a laptop, and every error can be traced to a rule.
- Harder: a change in the table design may need a change in the rules.
- The rules were tuned on the reference tables, so 200 / 200 is optimistic. A one-off check of the other numbered tables in both editions first exposed header errors. After the fixes it left 2 differences in about 25,000 values, both from a footnote read as a row. It did not check row names.
- To know if it was right: a new edition loads without failed table checks (column count, totals, annual against quarterly values). If a new design breaks the rules, run the comparison again.
