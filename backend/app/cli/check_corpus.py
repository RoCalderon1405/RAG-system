import sys

from app.config import BACKEND_DIR
from app.domain.corpus import SOURCES
from app.infra.manifest import JsonManifest
from app.services.check_corpus import check_corpus


def main() -> int:
    data_dir = BACKEND_DIR.parent / "data"
    results = check_corpus(SOURCES, data_dir / "corpus", JsonManifest(data_dir / "manifest.json"))
    for file, status in results.items():
        print(f"{file}: {status}")
    return int(any(status != "valid" for status in results.values()))


if __name__ == "__main__":
    sys.exit(main())
