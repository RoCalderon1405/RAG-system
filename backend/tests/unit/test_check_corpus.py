import hashlib
from pathlib import Path

import pytest

from app.domain.corpus import ManifestEntry, ReportSource
from app.infra.manifest import JsonManifest
from app.services.check_corpus import check_corpus

pytestmark = pytest.mark.unit

DEC = ReportSource("steo", "2026-12", "https://example.test/dec26.pdf")
CONTENT = b"%PDF-december"


@pytest.fixture
def corpus_dir(tmp_path: Path) -> Path:
    path = tmp_path / "corpus" / DEC.file
    path.parent.mkdir(parents=True)
    path.write_bytes(CONTENT)
    return tmp_path / "corpus"


@pytest.fixture
def manifest(tmp_path: Path) -> JsonManifest:
    store = JsonManifest(tmp_path / "manifest.json")
    sha256 = hashlib.sha256(CONTENT).hexdigest()
    entry = ManifestEntry(DEC.file, DEC.url, DEC.report, DEC.edition, "2026-12-22", sha256)
    store.write({DEC.file: entry})
    return store


def test_recorded_file_is_valid(corpus_dir: Path, manifest: JsonManifest) -> None:
    assert check_corpus([DEC], corpus_dir, manifest) == {DEC.file: "valid"}


def test_deleted_file_is_missing(corpus_dir: Path, manifest: JsonManifest) -> None:
    (corpus_dir / DEC.file).unlink()

    assert check_corpus([DEC], corpus_dir, manifest) == {DEC.file: "missing"}


def test_changed_file_is_different(corpus_dir: Path, manifest: JsonManifest) -> None:
    (corpus_dir / DEC.file).write_bytes(CONTENT + b"!")

    assert check_corpus([DEC], corpus_dir, manifest) == {DEC.file: "different"}


def test_file_without_a_record_is_reported(corpus_dir: Path, tmp_path: Path) -> None:
    empty = JsonManifest(tmp_path / "empty.json")

    assert check_corpus([DEC], corpus_dir, empty) == {DEC.file: "not in the manifest"}
