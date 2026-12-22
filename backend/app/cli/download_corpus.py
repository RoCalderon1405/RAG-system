import sys
from datetime import date

from app.config import BACKEND_DIR
from app.domain.corpus import SOURCES
from app.infra.http import fetch
from app.infra.manifest import JsonManifest
from app.services.download_corpus import download_corpus


def main() -> int:
    data_dir = BACKEND_DIR.parent / "data"
    manifest = JsonManifest(data_dir / "manifest.json")
    results = download_corpus(SOURCES, data_dir / "corpus", manifest, fetch, date.today())
    for file, result in results.items():
        print(f"{file}: {result}")
    return int(any(result.startswith("failed") for result in results.values()))


if __name__ == "__main__":
    sys.exit(main())
