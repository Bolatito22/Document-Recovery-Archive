# Audit methodology and evidence log

Replace prompts with actual actions and observations. Do not present planned tests as completed results. Inspect the archive read-only or use working copies; do not modify source PDFs.

## Archive and sampling

- Archive description/custodian: a copy of the Village of Potsdam, New York, PDF records archive (agendas, minutes, notices, forms, plans, reports, budgets and a map), provided for the course. The Village is treated as the custodian.
- Approximate document count/date span and sampling frame: 718 PDFs (6,078 pages; the course describes it as about 800). Embedded creation dates run from 2005 to 2023, and one file has none. The sampling frame is all 718 files in the folder.
- How the frame was enumerated: `scripts/extract_metadata.py` listed every `.pdf` in the folder and ran `pdfinfo -isodates`, `pdffonts`, `pdftotext` (pages 1 to 3) and a SHA-256 checksum on each. Output: `inventory/sample/metadata_full.csv`.
- Sample design, size, and selection steps: a stratified purposive (maximum-variation) sample of 30 files, drawn by `scripts/select_sample.py`. Each file goes into the first stratum whose rule it matches; within a stratum, picks rotate across creation years, and the order within a year comes from a seeded hash, so the same input always gives the same 30 files. Details in `docs/sampling.md`.
- Strata (time period, type, length, metadata/text variation): nine strata: duplicate pair, metadata anomaly, very long (over 150 pages), forms or JavaScript, scans with no text layer, untagged non-Word production, Word 2007 to 2016, Word 365, and other tagged files. Time is covered by rotating across years, length by the very-long stratum and long scans, and metadata and text variation by the anomaly, scan and title-condition rules. Document type is not in the metadata, so it was coded by hand after sampling.
- Inclusion/exclusion rules and replacements: all 718 files were eligible. One byte-identical pair was included on purpose to test duplicate handling. No files were excluded or replaced.
- Access dates and source-handling controls: November 2026; extraction runs on November 27 (Nina, Tito) and November 28 (Sharon). PDFs were only read, never changed. Source PDFs and page images are not committed to the repository.
- Sampling limitations and generalizability: the sample deliberately over-represents unusual files, so it does not support population estimates; archive-wide figures come from the metadata of all 718 files. Verification covered one or two pages per document, the text-layer check on the full archive covers pages 1 to 3 only, and reviewers used different tool versions.

Assign stable document IDs. Include meaningful variation rather than only convenient files. State whether the sample supports population estimates; do not call it statistically representative unless the design supports that claim.

## Metadata and structure

For each sampled PDF record observed filename/path, file size, page count, PDF version, title, author, creator, producer, dates and date basis, and structural issues. Distinguish embedded metadata from information inferred from filenames or document contents. Preserve missing/conflicting values as observations rather than silently normalizing them.

Suggested Poppler checks:

```sh
pdfinfo "sample.pdf"
pdftotext -layout -f 1 -l 3 "sample.pdf" -
```

Record exact commands, tool versions, dates, and errors. Test relevant pages such as first/middle/last and pages with tables, columns, images, or unusual typography. A short command-line preview is diagnostic only, not a full quality evaluation.

## Extraction tests

Record whether text is selectable and usable, partial/garbled, absent/image-only, or untested. Do not equate command success with usable output. Document the tool/version, settings, page range, output reference, outcome, and quality notes in the inventory.

Suggested tests:

```sh
pdfinfo "sample.pdf"
pdftotext -layout -f 1 -l 3 "sample.pdf" "sample.txt"
pdftoppm -f 1 -l 3 -r 300 -png "sample.pdf" "page"
tesseract "page-1.png" stdout
```

Adjust page ranges to the sample. Treat OCR as a test on rendered pages or copies, not as authorization to replace source PDFs. Record language and preprocessing settings. Note skew, low resolution, handwriting, tables, columns, and mixed scanned/digital pages where observed.

## Verification

For every page designated as a verification sample, compare the complete extracted page text against the rendered original using a consistent checking procedure. Record page number, checker/date, result, meaningful errors, and uncertainty. A visual spot-check is not complete verification. Suggested categories: omissions, substitutions, reading order, punctuation/diacritics, headers/footers, tables/layout, encoding artifacts, and OCR uncertainty. Use excerpts only if permitted; otherwise record the page and error description without reproducing text.

## Reproducibility log

| Date | Operator | Document IDs | Tool/version | Exact command/settings | Pages | Output reference | Result/issues |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-27 | Nina | 3, 53, 59, 65, 665, 859, 860, 940, 971, 1119 | pdftotext 22.02.0; Tesseract 4.1.1 | `scripts/extract_text.sh`, `scripts/ocr_scans.sh` (300 dpi, --psm 3) | all pages; 5 pages verified | `evidence/extraction/nina/` | 24 errors on 5 verified pages; details in `errors_nina.csv` |
| 2026-11-27 | Tito | 8, 33, 56, 70, 492, 654, 715, 885, 1004, 1104 | pdftotext 24.02.0; Tesseract 5.3.4 | same scripts | all pages; 10 pages verified | `evidence/extraction/tito/` | 31 errors on 10 verified pages; details in `errors_tito.csv` |
| 2026-11-28 | Sharon | 45, 55, 63, 201, 268, 756, 905, 1007, 1008, 1109 | pdftotext 24.02.0; Tesseract 5.3.4 | same scripts | all pages; 10 pages verified | `evidence/extraction/Sharon/` | 2 errors on 10 verified pages, plus 1 noted on page 5 of 1109; details in `errors_sharon.csv` |

## Team review and synthesis

Assign responsibility for sampling/metadata, extraction/verification, and database/reproducibility; have teammates cross-review records. Document disagreements and resolutions. Synthesize results with denominators (for example, `x of n sampled documents`), distinguish observations from interpretations, and tie each recommendation to evidence. Before publication, reconcile database and CSV, verify reproducibility, and remove sensitive paths or confidential content.
