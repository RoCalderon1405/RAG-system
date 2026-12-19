# Corpus

Source: U.S. Energy Information Administration (EIA), https://www.eia.gov. U.S. Government publications are in the public domain (EIA "Copyrights and Reuse": https://www.eia.gov/about/copyrights_reuse.php). We credit EIA as the source anyway. Some figures or photos inside EIA reports may come from third parties; we index text and tables only. Answers are not investment advice.

| Put in `data/corpus/` | Report | Editions | Download |
|---|---|---|---|
| `steo/steo_YYYY-MM.pdf` | Short-Term Energy Outlook | Dec 2025 → Dec 2026 (13 files) | `https://www.eia.gov/outlooks/steo/archives/<mon><yy>.pdf`, e.g. `dec26.pdf`, `nov26.pdf`, `dec25.pdf` |
| `steo/steo_2027-01.pdf` | Short-Term Energy Outlook | Jan 2027 (released 2027-01-12) | Ingest live in week 4 to demo incremental ingestion |
| `aeo/aeo2026_narrative.pdf` | Annual Energy Outlook 2026 narrative | April 2026 | https://eia.gov/outlooks/aeo/pdf/AEO_Narrative.pdf |
| `aeo/aeo2026_release_presentation.pdf` | AEO2026 release presentation | April 2026 | https://www.eia.gov/outlooks/aeo/pdf/AEO2026_Release_Presentation.pdf |
| `mer/mer_sec1.pdf`, `mer_sec7.pdf`, `mer_sec9.pdf` | Monthly Energy Review: overview, electricity, prices | Latest edition | https://www.eia.gov/totalenergy/data/monthly/ (section PDFs) |

Rules
- Name files by report and edition (`steo_2026-12.pdf`); the ingestion code reads `report` and `edition` from the path.
- PDFs are git-ignored. Commit `data/manifest.json` (file, url, report, edition, download date, sha256) and a `make download-corpus` script so anyone can rebuild the corpus.
- Stretch (after launch): AEO2026 XLSX data tables for a text-to-SQL tool.
