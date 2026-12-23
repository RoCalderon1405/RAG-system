"""Score one PDF reader against data/reference_tables.json and write a report.

Usage: python evals/pdf_readers/compare.py pdfplumber-aligned
"""

import importlib.metadata
import json
import sys
import time
from pathlib import Path

import psutil
from readers import READERS
from scoring import score_table

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "evals" / "reports" / "pdf_readers"


def main(name: str) -> None:
    reader = READERS[name]()
    references = json.loads((ROOT / "data" / "reference_tables.json").read_text("utf-8"))
    tables = {}
    for reference in references:
        pdf = ROOT / "data" / "corpus" / "steo" / f"steo_{reference['edition']}.pdf"
        started = time.perf_counter()
        rows, text = reader.read(pdf, reference["page"])
        seconds = round(time.perf_counter() - started, 1)
        score = score_table(rows, text, reference)
        cells = len(reference["cells"])
        tables[reference["id"]] = {"cells": cells, "seconds": seconds, **vars(score)}
        print(f"{reference['id']}: {score.correct}/{cells} in {seconds} s", flush=True)

    memory = psutil.Process().memory_info()
    cells = sum(table["cells"] for table in tables.values())
    correct = sum(table["correct"] for table in tables.values())
    report = {
        "reader": name,
        "package": f"{reader.package} {importlib.metadata.version(reader.package)}",
        "cells": cells,
        "correct": correct,
        "accuracy": round(correct / cells, 3),
        "seconds_per_page": round(sum(t["seconds"] for t in tables.values()) / len(tables), 1),
        # peak_wset only exists on Windows
        "peak_memory_mb": round(getattr(memory, "peak_wset", memory.rss) / 1e6),
        "tables": tables,
    }
    REPORTS.mkdir(parents=True, exist_ok=True)
    content = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    (REPORTS / f"{name}.json").write_text(content, encoding="utf-8", newline="\n")
    print(f"{name}: {correct}/{cells} correct")


if __name__ == "__main__":
    main(sys.argv[1])
