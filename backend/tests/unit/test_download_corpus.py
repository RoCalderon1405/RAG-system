import hashlib
import json
from datetime import date
from pathlib import Path

import pytest

from app.domain.corpus import ReportSource
from app.infra.manifest import JsonManifest
from app.services.download_corpus import download_corpus

pytestmark = pytest.mark.unit

NOV = ReportSource("steo", "2026-11", "https://example.test/nov26.pdf")
DEC = ReportSource("steo", "2026-12", "https://example.test/dec26.pdf")
TODAY = date(2026, 12, 22)


class FakeSite:
    def __init__(self, pages: dict[str, bytes]) -> None:
        self.pages = pages
        self.requests: list[str] = []

    def fetch(self, url: str) -> bytes:
        self.requests.append(url)
        if url not in self.pages:
            raise OSError("HTTP 403")
        return self.pages[url]


@pytest.fixture
def site() -> FakeSite:
    return FakeSite({NOV.url: b"%PDF-november", DEC.url: b"%PDF-december"})


def run(
    sources: list[ReportSource], data_dir: Path, site: FakeSite, today: date = TODAY
) -> dict[str, str]:
    manifest = JsonManifest(data_dir / "manifest.json")
    return download_corpus(sources, data_dir / "corpus", manifest, site.fetch, today)


def read_manifest(data_dir: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = json.loads((data_dir / "manifest.json").read_text("utf-8"))
    return entries


def test_saves_files_and_records_their_origin(tmp_path: Path, site: FakeSite) -> None:
    results = run([NOV, DEC], tmp_path, site)

    assert results == {NOV.file: "downloaded", DEC.file: "downloaded"}
    assert (tmp_path / "corpus/steo/steo_2026-12.pdf").read_bytes() == b"%PDF-december"
    manifest = read_manifest(tmp_path)
    assert [entry["edition"] for entry in manifest] == ["2026-11", "2026-12"]
    assert manifest[1] == {
        "file": "steo/steo_2026-12.pdf",
        "url": DEC.url,
        "report": "steo",
        "edition": "2026-12",
        "downloaded_on": "2026-12-22",
        "sha256": hashlib.sha256(b"%PDF-december").hexdigest(),
    }


def test_does_not_download_a_file_that_is_already_valid(tmp_path: Path, site: FakeSite) -> None:
    run([DEC], tmp_path, site)

    results = run([DEC], tmp_path, site, date(2027, 1, 1))

    assert results == {DEC.file: "unchanged"}
    assert site.requests == [DEC.url]
    assert read_manifest(tmp_path)[0]["downloaded_on"] == "2026-12-22"


def test_one_failure_does_not_stop_the_others(tmp_path: Path, site: FakeSite) -> None:
    del site.pages[NOV.url]

    results = run([NOV, DEC], tmp_path, site)

    assert results == {NOV.file: "failed: HTTP 403", DEC.file: "downloaded"}
    assert [entry["edition"] for entry in read_manifest(tmp_path)] == ["2026-12"]


def test_rejects_a_response_that_is_not_a_pdf(tmp_path: Path, site: FakeSite) -> None:
    site.pages[DEC.url] = b"<html>Access denied</html>"

    results = run([DEC], tmp_path, site)

    assert results == {DEC.file: "failed: the response is not a PDF"}
    assert not (tmp_path / "corpus" / DEC.file).exists()


def test_rejects_content_that_differs_from_the_manifest(tmp_path: Path, site: FakeSite) -> None:
    run([DEC], tmp_path, site)
    before = read_manifest(tmp_path)
    (tmp_path / "corpus" / DEC.file).unlink()
    site.pages[DEC.url] = b"%PDF-replaced"

    results = run([DEC], tmp_path, site)

    assert results == {DEC.file: "failed: the content differs from the manifest"}
    assert not (tmp_path / "corpus" / DEC.file).exists()
    assert read_manifest(tmp_path) == before
