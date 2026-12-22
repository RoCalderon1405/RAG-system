import hashlib
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path

from app.domain.corpus import ManifestEntry, ManifestStore, ReportSource


def download_corpus(
    sources: Sequence[ReportSource],
    corpus_dir: Path,
    store: ManifestStore,
    fetch: Callable[[str], bytes],
    today: date,
) -> dict[str, str]:
    """Download the missing reports and return one result per file."""
    manifest = store.read()
    results: dict[str, str] = {}

    for source in sources:
        path = corpus_dir / source.file
        recorded = manifest.get(source.file)
        if recorded and path.exists() and _sha256(path.read_bytes()) == recorded.sha256:
            results[source.file] = "unchanged"
            continue

        try:
            content = fetch(source.url)
        except OSError as error:
            results[source.file] = f"failed: {error}"
            continue

        if not content.startswith(b"%PDF-"):
            results[source.file] = "failed: the response is not a PDF"
            continue
        # The manifest is the reference: a different file is never accepted silently.
        if recorded and _sha256(content) != recorded.sha256:
            results[source.file] = "failed: the content differs from the manifest"
            continue

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        if not recorded:
            manifest[source.file] = ManifestEntry(
                file=source.file,
                url=source.url,
                report=source.report,
                edition=source.edition,
                downloaded_on=today.isoformat(),
                sha256=_sha256(content),
            )
        results[source.file] = "downloaded"

    store.write(manifest)
    return results


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()
