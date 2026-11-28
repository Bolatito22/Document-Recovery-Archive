# PDF Archive Audit

Team audit of an archive of 718 PDF documents from the Village of Potsdam, New York (the course describes it as roughly 800). We examined what the archive contains, how consistently it is organized, what metadata and usable text it holds, which preservation risks it shows, and how it should be preserved and governed. The audit is observational: the original PDFs were only read, never modified, repaired, converted or reorganized.

Course project for ENGL 5290 (Content Strategy), Iowa State University. The source PDFs are not in this repository.

## Team and scope

- **Team:** Nina, Sharon and Tito (Bolatito Abolade). Each member was assigned 10 of the 30 sample files, ran the extraction and OCR on them, and verified pages by hand. Everyone contributed to the sampling, database, scripts and documentation, as the Git history shows.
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

**Tools.** Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`; 22.02.0 for Nina's runs, 24.02.0 for Tito's), Tesseract (4.1.1 for Nina, 5.3.4 for Tito), SQLite and Python 3. Exact commands and versions are in each `extraction_log.csv`. Because versions differ, OCR output may differ slightly between members.

## Findings so far

These counts cover the 20 files reviewed by Nina and Tito. **Sharon's 10 files are not yet included, so the figures below must be updated before submission.**

- **Archive level (all 718 files):** 140 have no fonts and so no text layer, and 132 of them are stored rotated 270 degrees. 231 have no embedded title, and one title appears on 124 files, which suggests titles inherited from Word templates. 38 files belong to 18 groups of byte-identical duplicates. 12 files contain XFA forms.
- **Metadata is unreliable evidence (20 files):** the embedded title was missing for 12 files and inconsistent with the content for 5; the author was missing for 15. The embedded date matched the content for 12 files. A batch of 29 files shares the embedded date 2023-10-08, so that date records a re-save, not when the document was made.
- **Duplicates outside the sample:** 8.pdf is byte-identical to 12.pdf, so sampling alone would not have found every duplicate pair.
- **Text layer:** 7 of the 20 files have no text layer and need OCR. 13 have a text layer.
- **Extraction quality (15 verified pages):**
  - pdftotext: 5 pages usable as is and 4 usable with fixes. Errors were mostly reading order, with forms and tables scrambled (for example, column headings split from their tables).
  - Tesseract: 4 pages usable with fixes and 2 unusable (a color-coded recycling calendar and a bold event poster). Most Tesseract errors were misread characters, such as "L5 October 2018" for "15 October 2018" and "8168-22" for "§168-22". 19 of its 34 recorded errors changed meaning, against 4 of 21 for pdftotext.
  - Tesseract's reported word confidence stayed above 90 on pages with meaning-changing errors, so confidence scores do not flag these errors. Text from scans needs human checking before it is relied on.

**[To complete after Sharon's files are added: update the counts above, add findings on very long documents and the remaining forms, and state denominators for all 30 files.]**

## Preservation and governance recommendations

**[To be written by the team after the findings are complete. See `docs/leadership_memo_template.md` for the outline.]**

## Limitations

- The sample is purposive, not random, so it does not support population estimates.
- Verification covers one page (or two) per document, not whole documents.
- The text-layer check on the full archive covers pages 1 to 3 only.
- Document type is not in the metadata and was coded by hand for the sample only.
- OCR was run with different Tesseract versions by different members.
