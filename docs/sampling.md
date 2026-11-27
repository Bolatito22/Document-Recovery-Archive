# Sampling method

## Files
- `scripts/extract_metadata.py` – runs `pdfinfo -isodates`, `pdffonts` and `pdftotext` (pages 1–3) on every PDF and adds a SHA-256 checksum. Output: `inventory/sample/metadata_full.csv` (718 rows). The PDFs are read only and never changed.
- `scripts/select_sample.py` – assigns every file to one stratum and draws the sample. Output: `inventory/sample/sample_30.csv` (the 30 files, with the reason each was chosen) and `inventory/sample/strata_summary.csv` (how many archive files fall in each stratum).
- To reproduce, from the repository root: `python3 scripts/extract_metadata.py <archive folder> inventory/sample/metadata_full.csv`, then `python3 scripts/select_sample.py inventory/sample/metadata_full.csv inventory/sample/sample_30.csv inventory/sample/strata_summary.csv`. The seed is fixed, so the same inputs give the same 30 files.

## Approach
Stratified purposive (maximum-variation) sample. Each file goes into the first stratum whose rule it matches:

| Stratum | In archive | Sampled | Rule |
|---|---|---|---|
| duplicate_pair | 2 | 2 | one byte-identical pair (same SHA-256), chosen by seed |
| metadata_anomaly | 2 | 2 | pdfinfo error or no creation date |
| very_long | 3 | 1 | more than 150 pages |
| form_or_javascript | 12 | 3 | XFA/AcroForm or JavaScript |
| scanned_no_text_layer | 138 | 8 | no embedded fonts (no text layer) |
| untagged_other_production | 41 | 5 | untagged, has text, non-Word tools |
| word_2007_2016 | 245 | 4 | tagged Word 2007/2013/2016 exports |
| word_365 | 269 | 4 | tagged Word for Office/Microsoft 365 exports |
| other_tagged | 6 | 1 | everything else (PowerPoint, Excel, ArcMap, InDesign…) |

Inside each stratum, picks rotate across creation years, and within a year the script prefers a title condition (blank / repeated / unique) that hasn't been picked yet. For scans, the 8 picks include the 2 unrotated scans and at least 2 long scans (over 40 pages).

## Archive-level observations from metadata_full.csv (all 718 files)
- 140 files have no fonts and very little extractable text on pages 1–3; all are untagged and most (132) have Page rot 270.
- 18 groups of byte-identical duplicates (20 extra copies).
- 231 files have no Title; many others carry a title repeated across files (one title appears on 124 files), which suggests titles inherited from Word templates.
- Creation dates run from 2005 to 2023, with most files from 2014–2023; one file (715.pdf) has no date.
- 15 files contain XFA/AcroForm forms and/or JavaScript.

## Limits to keep in mind
- The sample deliberately over-represents unusual files, so its percentages describe the sample only and shouldn't be generalized to all 718 files. Use `inventory/sample/strata_summary.csv` for archive-level counts.
- The text-layer check covers pages 1–3 only. Font count is a strong indicator but needs confirming by opening the files.
- Document type (agenda, minutes, form, report…) is not in the metadata yet; it has to be coded by opening the files.
- Some sampled files also have duplicates outside the sample (8.pdf = 12.pdf, 70.pdf = 69.pdf, 1109.pdf = 1110.pdf).
- Strata and quotas were proposed with help from Claude (AI) and agreed by the team.
