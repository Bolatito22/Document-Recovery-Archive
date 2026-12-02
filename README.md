# PDF Archive Audit

Team audit of an archive of 718 PDF documents from the Village of Potsdam, New York (the course describes it as roughly 800). We examined what the archive contains, how consistently it is organized, what metadata and usable text it holds, which preservation risks it shows, and how it should be preserved and governed. The audit is observational: the original PDFs were only read, never modified, repaired, converted or reorganized.

Group project for ENGL 5290 (Content Strategy).

## Team and scope

- **Team:** Nina, Sharon and Tito. Each member was assigned 10 of the 30 sample files, ran the extraction and OCR on them, and verified pages by hand. Everyone contributed to the sampling, database, scripts, and documentation, as the Git history shows.
- **Archive:** 718 PDFs (6,078 pages) of village records: agendas, minutes, notices, forms, plans, reports, budgets and a map.
- **Date range:** embedded creation dates run from 2005 to 2023, with most files from 2014 to 2023. One file has no creation date.
- **Sample:** 30 files chosen by a stratified, maximum-variation method (see `docs/sampling.md`). The sample deliberately over-represents unusual files, so its percentages describe the sample only, not all 718 files.
- **Audit dates:** November 2026.

## Repository map

| Path | What it holds |
| --- | --- |
| `inventory/archive_audit.sqlite` | The authoritative SQLite inventory (documents, extraction runs, verification checks). |
| `inventory/documents.csv`, `extraction_runs.csv`, `verification_checks.csv` | CSV export of each table, rebuilt from the database. |
| `inventory/schema.sql` | Database schema. |
| `inventory/build_inventory.py` | Rebuilds the database and CSVs from the reviewers' CSV files. |
| `inventory/sample/` | `metadata_full.csv` (pdfinfo, fonts and SHA-256 for all 718 files), `sample_30.csv`, `strata_summary.csv`, `assignments.csv`. |
| `scripts/` | `extract_metadata.py`, `select_sample.py`, `extract_text.sh` (pdftotext), `ocr_scans.sh` (Tesseract). |
| `evidence/extraction/<name>/` | Each member's raw extraction output plus `extraction_log.csv`, `verified_pages_<name>.csv`, `errors_<name>.csv` and `content_reviews_<name>.csv`. |
| `docs/` | `methodology.md`, `sampling.md` and the leadership memo template. |

## Method

1. **Metadata:** `pdfinfo`, `pdffonts` and a SHA-256 checksum for every file (`scripts/extract_metadata.py`).
2. **Sample:** 30 files drawn from nine strata, such as scans with no text layer, XFA forms, Word exports and duplicates.
3. **Extraction:** pdftotext for files with a text layer, and Tesseract OCR (pages rendered at 300 dpi) for scans with none.
4. **Verification:** for each file, at least one page was compared in full against the original PDF. Errors were recorded by type and severity.
5. **Inventory:** reviewers' CSVs are loaded into SQLite with `python3 inventory/build_inventory.py`, which rebuilds the database from scratch each time, so team members add CSVs and re-run instead of merging binary files.

**Use of AI.** Strata and quotas were proposed with help from Claude (an LLM) and agreed by the team. Likely extraction errors were pre-flagged by Claude, and a human reviewer then checked each one against the original PDF, added errors found independently, and confirmed or rejected the rest.

**Tools.** Poppler (pdfinfo, pdftotext, pdftoppm; 22.02.0 for Nina’s runs, 24.02.0 for Tito’s; pdftotext 24.02.0 for Sharon’s runs), Tesseract (4.1.1 for Nina, 5.3.4 for Tito and Sharon), SQLite and Python 3. Exact commands and versions are in each extraction_log.csv. Because versions differ, OCR output may differ slightly between members.

## Findings

These counts cover all 30 sampled files (10 per reviewer) and 25 hand-verified pages. Archive-level counts come from the metadata of all 718 files.

- **Archive level (all 718 files):** 140 have no fonts and so no text layer, and 132 of them are stored rotated 270 degrees. 231 have no embedded title, and one title appears across 124 files, suggesting titles inherited from Word templates. 38 files belong to 18 groups of byte-identical duplicates. 12 files contain XFA forms. A batch of 29 files shares the embedded creation date 2023-10-08, so for those files that date records a re-save, not when the document was made.
- **Contents (30 files):** notices (6), forms (5), minutes (4), agendas, budgets, plans and reports (3 each), applications (2) and a map (1). Some documents come from outside the village, such as a New York State birth-record application and an EPA report.
- **Metadata is unreliable evidence (30 files):** the embedded title was missing for 13 files and inconsistent with the content for 5 (reliable for 12). The author was missing for 25, inconsistent for 2 and reliable for 1. The embedded date matched the content for 19, was inconsistent for 4, missing for 4, and could not be checked for 3 because the document gives no date.
- **Duplicates outside the sample:** 8.pdf is byte-identical to 12.pdf, 70.pdf to 69.pdf and 1109.pdf to 1110.pdf, so sampling alone would not have found every duplicate.
- **Text layer (30 files):** 10 have no text layer, 2 have a partial one (55.pdf, a 198-page plan, and 65.pdf, a map whose labels extract as fragments), and 18 have a usable text layer. 11 need OCR.
- **Extraction quality (25 verified pages):**
  - pdftotext (15 pages): 11 usable as is and 4 usable with fixes. 4 of its 21 recorded errors changed meaning. Errors were mostly reading order, with forms and tables scrambled (for example, column headings split from their tables).
  - Tesseract (10 pages): 3 usable as is, 5 usable with fixes and 2 unusable (a color-coded recycling calendar and a bold event poster). 19 of its 37 recorded errors changed meaning. Most were misread characters or missing text, such as "L5 October 2018" for "15 October 2018", "8168-22" for "§168-22" and "14%" for "1.4%".
  - Tesseract's reported word confidence stayed above 90 on pages with meaning-changing errors, so confidence scores do not flag these errors. Text from scans needs human checking before it is relied on.
  - Results varied across similar budget scans: page 1 of 940.pdf had 9 errors (6 changing meaning), 1007.pdf had 2 minor errors and 1109.pdf had none. Scan quality, the Tesseract version (4.1.1 or 5.3.4) and how strictly each reviewer counted may all play a part, so these error counts are indicative only.
- **Very long documents:** six sampled files have 33 pages or more (1109, 1007, 885, 33, 940 and 55). Four are scans with no text layer, three of them budgets of 33 to 43 pages. 55.pdf has 198 pages and a partial text layer (about 35,000 words), so some of its pages need OCR. Verification covered one or two pages of each.
- **Forms:** the four XFA forms in the sample (3, 56, 59 and 63) extracted with correct wording through pdftotext, because they carry a static text layer. Their problems were reading order and the format itself: XFA with JavaScript is an obsolete form technology, and 3.pdf already makes Poppler report an error.

## Preservation and governance recommendations

Each recommendation follows from the findings above. Owners are suggestions for the organization to confirm.

| Priority | Action | Evidence | Suggested owner |
| --- | --- | --- | --- |
| Immediate | Keep the original PDFs unchanged and read-only. Keep the SHA-256 baseline in `metadata_full.csv` and recheck it each year. | Originals were the only reliable source during the audit. | Records lead in the clerk's office |
| Immediate | Resolve the duplicate groups: keep one copy of each and log which files were removed. | 38 files in 18 byte-identical groups. | Records lead |
| Near term | Adopt a naming and metadata standard: filenames such as `2018-10-15_trustees_minutes.pdf`, and a required title, content date, issuing office and document type, entered by staff and checked at intake. | Numeric filenames; titles missing for 13 and wrong for 5 of 30; authors missing for 25; 29 files share one re-save date. | Clerk's office |
| Near term | Classify documents by type and office with a short shared list, such as the one used in the inventory. | Document type exists nowhere in the metadata. | Clerk's office |
| Staged | Make searchable PDF/A copies of scans with OCR, linked to their originals. Have a person check figures in budgets and legal records. Add a short text description to calendars, posters and maps. | 10 of 30 files have no text layer; 19 of 37 Tesseract errors changed meaning; confidence scores missed them. | Records lead, with department staff for checking |
| Staged | Convert XFA forms to flat copies and keep the originals. | 12 XFA files archive-wide; one already causes a Poppler error. | Records lead |
| Ongoing | Check new documents against the standard when they are added, and review the archive once a year. | Problems span 2005 to 2023, so they come from everyday practice. | Clerk's office |

## Limitations

- The sample is purposive, not random, so it does not support population estimates.
- Verification covers one page (or two) per document, not whole documents.
- Reviewers may have counted errors with different strictness, and two Tesseract versions were used, so error counts are indicative.
- The text-layer check on the full archive covers pages 1 to 3 only.
- Document type is not in the metadata and was coded by hand for the sample only.
