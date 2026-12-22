from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ReportSource:
    report: str
    edition: str  # YYYY-MM
    url: str

    @property
    def file(self) -> str:
        """Path relative to the corpus folder."""
        return f"{self.report}/{self.report}_{self.edition}.pdf"


@dataclass(frozen=True)
class ManifestEntry:
    file: str
    url: str
    report: str
    edition: str
    downloaded_on: str  # YYYY-MM-DD
    sha256: str


class ManifestStore(Protocol):
    """Reads and writes the recorded files, keyed by their path in the corpus folder."""

    def read(self) -> dict[str, ManifestEntry]: ...

    def write(self, entries: dict[str, ManifestEntry]) -> None: ...


STEO_ARCHIVE = "https://www.eia.gov/outlooks/steo/archives"

SOURCES = (
    ReportSource("steo", "2026-11", f"{STEO_ARCHIVE}/nov26.pdf"),
    ReportSource("steo", "2026-12", f"{STEO_ARCHIVE}/dec26.pdf"),
)
