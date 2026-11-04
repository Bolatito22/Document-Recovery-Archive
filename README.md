# PDF Archive Audit

Team audit of an approximately 800-document PDF archive, examining archive contents and organization, metadata, usable text, preservation risks, and future governance.

> **Starter repository:** No source PDFs or audit results have been added yet. Findings must be based on the team's actual sample; do not treat templates as results. The audit is observational and will not modify, repair, convert, or reorganize original documents.

## Team and scope

- Team: [names and roles]
- Archive/custodian: [describe]
- Archive date range and approximate size: [describe]
- Sample size and selection method: [describe]
- Audit dates: [describe]

## Repository map

- `inventory/schema.sql` — SQLite schema for documents, extraction runs, and page verification.
- `inventory/documents_template.csv` — inventory/export header template.
- `docs/methodology.md` — sampling, metadata, extraction, and verification protocol.
- `docs/leadership_memo_template.md` — final leadership memo outline.
- `evidence/screenshots/` — approved, redacted screenshots for visual comparison; add captions and source/page references without placing confidential material here.

## Getting started

Create a local database with SQLite:

```sh
sqlite3 inventory/archive_audit.sqlite < inventory/schema.sql
```

Populate the database from the documented sample. Keep the SQLite database as the authoritative inventory and export the `documents` table to a final CSV when complete. Record tool versions, exact commands, tested page ranges, and verification results in the methodology/evidence logs.

Planned tools include Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`) and Tesseract for OCR tests. Record which tools and versions were actually used. Do not claim a workflow was tested until results have been recorded.

## Findings and recommendations

Complete after the audit, with sample denominators and evidence references:

- Archive contents and organization: [findings]
- Metadata and text-layer availability: [findings]
- Extraction accuracy and recurring errors: [findings]
- Demonstrated preservation risks: [findings]
- Prioritized preservation and governance recommendations: [actions, owners, timing]
- Sampling limitations: [limitations]

Do not commit the source archive or unredacted screenshots unless the organization explicitly authorizes public distribution. Retain originals unchanged; treat OCR/normalized files as documented derivatives linked to their source.
