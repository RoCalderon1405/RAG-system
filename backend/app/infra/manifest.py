import json
from dataclasses import asdict
from pathlib import Path

from app.domain.corpus import ManifestEntry


class JsonManifest:
    def __init__(self, path: Path) -> None:
        self._path = path

    def read(self) -> dict[str, ManifestEntry]:
        if not self._path.exists():
            return {}
        entries = [ManifestEntry(**item) for item in json.loads(self._path.read_text("utf-8"))]
        return {entry.file: entry for entry in entries}

    def write(self, entries: dict[str, ManifestEntry]) -> None:
        items = [asdict(entries[file]) for file in sorted(entries)]
        self._path.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8", newline="\n")
