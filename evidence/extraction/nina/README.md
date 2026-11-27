# Nina's 10 files: extraction outputs and verification

## What is here
- `<doc>/pdftotext_p<N>.txt`, `pdftotext_full.txt` – existing text layer, extracted with pdftotext (3, 53, 59, 65, 665, 1119).
- `<doc>/tesseract_p<N>.txt`, `.tsv`, `tesseract_full.txt` – OCR output for the scans (859, 860, 940, 971). The `.tsv` files hold Tesseract's confidence score for each word.
- `extraction_log.csv` – one row per extraction test: tool, version, exact command, pages, output folder. Loaded into `extraction_tests` in the database.
- `verified_pages_nina.csv` – the 5 pages verified by hand (one per kind of file: 665, 53, 971, 940, 859). The scope was cut from 13 pages to 5 because of time; each of the 5 was checked completely against the rendered page.
- `errors_nina.csv` – every confirmed error, with the extracted and correct text, type and severity. Claude pre-flagged suspected errors in a side-by-side viewer; Nina confirmed or rejected each one (the viewer contains page images, so it is kept out of the repository).
- `content_reviews_nina.csv` – Nina's review of each of her 10 documents: type, actual title, content date, issuing body, and whether the metadata title, author and date are reliable.

## How each page was verified
The PDF page and the matching `.txt` file were compared side by side, line by line, recording:
1. roughly how many words are on the page (`words_on_page`),
2. how many errors (`error_count`), and each error in `error_log.csv` using the error types in `../../database/schema.sql` (character misread, missing text, extra/garbage text, reading order, table/columns, handwriting/signature, stamp/image text, form field content, other),
3. an overall judgment: usable as is / usable with fixes / unusable.

## Reproduce
From the repository root, with ARCHIVE set to the folder holding the PDFs:
```
bash scripts/extract_text.sh nina $ARCHIVE/3.pdf $ARCHIVE/59.pdf $ARCHIVE/53.pdf $ARCHIVE/65.pdf $ARCHIVE/665.pdf $ARCHIVE/1119.pdf
bash scripts/ocr_scans.sh nina $ARCHIVE/859.pdf
bash scripts/ocr_scans.sh nina $ARCHIVE/860.pdf
bash scripts/ocr_scans.sh nina $ARCHIVE/971.pdf
bash scripts/ocr_scans.sh nina $ARCHIVE/940.pdf 1 43
```
Tools: pdftotext/pdftoppm 22.02.0 (Poppler), Tesseract 4.1.1 with English data. Run on 2026-11-27 with Claude's help.

## First impressions from the outputs
These came from a quick look at the outputs before verification; the verified results are in `verified_pages_nina.csv`, `errors_nina.csv` and `content_reviews_nina.csv`:
- **665.pdf / 1119.pdf:** the text is an Oct 15, 2018 executive session and an Apr 3, 2023 public hearing, but both metadata titles describe January 21, 2013 meetings, which suggests titles carried over from a Word template. 1119 also says the hearing was "held … at 5:50" and "opened … at 5:47", which looks like an error in the source document, so check it is not an extraction error.
- **940.pdf (2019 budget, 43 pages):** average OCR confidence is high (about 90), but account codes are misread on page 1 (e.g. A1010 read as "A1LO16", A1210 as "Al210"). Page 32's header shows "2/28/2017" where page 1 shows "2/28/2018": check whether that is OCR or the source.
- **971.pdf (December 2021 events flyer):** the image is only 82 ppi. The large stylized "DECEMBER EVENTS 2021" title is missing from the OCR, and some rows are garbled. The metadata creation date is 2023, while the content is about 2021.
- **859.pdf / 860.pdf (2021 recycling calendar):** byte-identical files. The calendar grid comes out mostly as fragments; mean OCR confidence about 51.
- **65.pdf:** looks like a map; street labels come out as broken fragments, so word-level verification may not make sense. Consider judging it as a whole.
- **53.pdf, 59.pdf, 3.pdf (forms):** text comes out, but labels and Yes/No options are separated from their questions (reading order). 3.pdf triggers a "Can't get Fields array" warning in Poppler.

## Verification result and Nina's note
Claude flagged 26 suspected errors across the 5 pages; Nina checked each against the PDF, confirmed 24 and rejected 2 (both minor). Nina's note: Claude's flags helped, and on some minor mistakes they were sharper than my own eyes; every error was still confirmed by me against the original page.
