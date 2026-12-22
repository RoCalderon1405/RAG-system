from collections.abc import Sequence
from pathlib import Path

from app.domain.corpus import FileStatus, ManifestStore, ReportSource, fingerprint


def check_corpus(
    sources: Sequence[ReportSource], corpus_dir: Path, store: ManifestStore
) -> dict[str, FileStatus]:
    """Compare each expected file with its record in the manifest."""
    manifest = store.read()
    results: dict[str, FileStatus] = {}

    for source in sources:
        path = corpus_dir / source.file
        recorded = manifest.get(source.file)
        if not path.exists():
            results[source.file] = "missing"
        elif recorded is None:
            results[source.file] = "not in the manifest"
        elif fingerprint(path.read_bytes()) == recorded.sha256:
            results[source.file] = "valid"
        else:
            results[source.file] = "different"

    return results
