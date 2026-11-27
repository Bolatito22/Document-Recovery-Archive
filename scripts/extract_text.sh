#!/usr/bin/env bash
# Extract the existing text layer with pdftotext (Poppler): one file per page plus one full file.
# Run from the repository root, giving the path to each PDF in the archive:
#   bash scripts/extract_text.sh <person> /path/to/archive/3.pdf [/path/to/archive/59.pdf ...]
# Output: evidence/extraction/<person>/<doc>/pdftotext_full.txt and pdftotext_p<N>.txt
# The PDFs are only read, never changed.
set -euo pipefail
person="$1"; shift
for pdf in "$@"; do
  doc="$(basename "$pdf" .pdf)"; out="evidence/extraction/$person/$doc"; mkdir -p "$out"
  pages=$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')
  pdftotext -enc UTF-8 "$pdf" "$out/pdftotext_full.txt"
  for ((p=1; p<=pages; p++)); do
    pdftotext -enc UTF-8 -f "$p" -l "$p" "$pdf" "$out/pdftotext_p$p.txt"
  done
  echo "$pdf: $pages pages -> $out"
done
