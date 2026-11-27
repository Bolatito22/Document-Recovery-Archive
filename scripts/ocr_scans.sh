#!/usr/bin/env bash
# OCR scanned PDFs with Tesseract. Pages are rendered by pdftoppm at 300 dpi, which applies the
# PDF's /Rotate value, so pages stored with "Page rot: 270" come out upright before OCR.
# Run from the repository root:
#   bash scripts/ocr_scans.sh <person> /path/to/archive/940.pdf [first_page last_page]
# Output: evidence/extraction/<person>/<doc>/tesseract_p<N>.txt, tesseract_p<N>.tsv (word confidences)
# and tesseract_full.txt (all pages run so far, in page order). The PDF is only read, never changed.
set -euo pipefail
person="$1"; pdf="$2"; doc="$(basename "$pdf" .pdf)"
pages=$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')
first="${3:-1}"; last="${4:-$pages}"
out="evidence/extraction/$person/$doc"; tmp="$(mktemp -d)"; mkdir -p "$out"
for ((p=first; p<=last; p++)); do
  pdftoppm -r 300 -f "$p" -l "$p" -png "$pdf" "$tmp/page"
  img=$(ls "$tmp"/page*.png)
  tesseract "$img" "$out/tesseract_p$p" -l eng --psm 3 txt tsv 2>/dev/null
  rm -f "$tmp"/page*.png
done
rm -rf "$tmp"
ls "$out"/tesseract_p*.txt | sed 's/.*tesseract_p\([0-9]*\)\.txt/\1/' | sort -n | while read n; do
  printf '\n===== page %s =====\n' "$n"; cat "$out/tesseract_p$n.txt"; done > "$out/tesseract_full.txt"
echo "$pdf: OCR pages $first-$last -> $out"
