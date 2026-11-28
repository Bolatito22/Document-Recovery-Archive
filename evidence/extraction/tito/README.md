# Tito's extraction and verification (10 files)

Files: 715, 56, 70, 33, 654, 1104, 885, 492, 8, 1004 (assigned in `inventory/sample/assignments.csv`).

## What is here
- `<doc>/` folders: raw output. `pdftotext_*` for files with a text layer; `tesseract_*` (text and word-confidence TSV) for the three scans (70, 33, 654).
- `extraction_log.csv`: tool, version, exact command and date for every run.
- `verified_pages_tito.csv`: the page checked in full for each file, with word count, error count and quality rating.
- `errors_tito.csv`: each error found on those pages, with type and severity.
- `content_reviews_tito.csv`: document type, actual title, content date and a judgment of whether the embedded metadata is reliable.

## Method and disclosure
1. Text was extracted with `scripts/extract_text.sh` (Poppler pdftotext) or `scripts/ocr_scans.sh` (Tesseract) from the original PDFs, which were only read, never changed.
2. Likely errors were pre-flagged by an LLM (Claude), which compared the extracted text with the rendered page. A human reviewer (Tito) then checked each one against the original PDF, added errors found independently, and confirmed or rejected the rest.
3. One page per document was verified in full (page 12 for 33.pdf, and pages 1 and 2 for 885.pdf). Other pages are extracted but not verified, so results describe those pages, not whole documents.

## Tool versions
pdftotext/pdftoppm 24.02.0 (Poppler) and Tesseract 5.3.4. Nina's runs used Poppler 22.02.0 and Tesseract 4.1.1, so OCR results may differ slightly between team members.

## Quality rating used
"Usable with fixes" means the page has an error that changes meaning or three or more errors. Otherwise "usable as is".
