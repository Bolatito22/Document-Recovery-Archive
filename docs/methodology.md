# Audit methodology and evidence log

Replace prompts with actual actions and observations. Do not present planned tests as completed results. Inspect the archive read-only or use working copies; do not modify source PDFs.

## Archive and sampling

- Archive description/custodian: [complete]
- Approximate document count/date span and sampling frame: [complete]
- How the frame was enumerated: [complete]
- Sample design, size, and selection steps: [complete]
- Strata (time period, type, length, metadata/text variation): [complete]
- Inclusion/exclusion rules and replacements: [complete]
- Access dates and source-handling controls: [complete]
- Sampling limitations and generalizability: [complete]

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
| [date] | [name] | [IDs] | [tool/version] | [command] | [pages] | [reference] | [summary] |

## Team review and synthesis

Assign responsibility for sampling/metadata, extraction/verification, and database/reproducibility; have teammates cross-review records. Document disagreements and resolutions. Synthesize results with denominators (for example, `x of n sampled documents`), distinguish observations from interpretations, and tie each recommendation to evidence. Before publication, reconcile database and CSV, verify reproducibility, and remove sensitive paths or confidential content.
