#!/usr/bin/env python3
"""Extract pdfinfo metadata plus text-layer indicators for every PDF in a folder.
Usage: python3 extract_metadata.py <pdf_folder> <output_csv>
Tools: pdfinfo, pdffonts, pdftotext (Poppler). Read-only: PDFs are never modified."""
import csv, subprocess, sys, hashlib
from pathlib import Path

folder, out = Path(sys.argv[1]), Path(sys.argv[2])

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=120)
    return r.stdout, r.stderr

rows, fields = [], set()
pdfs = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".pdf")
for pdf in pdfs:
    m = {"Filename": pdf.name}
    m["sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    out_info, err_info = run(["pdfinfo", "-isodates", str(pdf)])
    for line in out_info.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            m[k.strip()] = v.strip()
    m["pdfinfo_errors"] = "yes" if err_info.strip() else "no"
    # fonts: a PDF with zero fonts has no text layer (usually a scan)
    out_f, _ = run(["pdffonts", str(pdf)])
    flines = out_f.splitlines()[2:]
    m["font_count"] = len(flines)
    # text check on first 3 pages
    out_t, _ = run(["pdftotext", "-f", "1", "-l", "3", "-layout", str(pdf), "-"])
    chars = sum(c.isalnum() for c in out_t)
    try:
        pages_checked = min(3, int(m.get("Pages", "0")))
    except ValueError:
        pages_checked = 0
    m["text_alnum_chars_p1_3"] = chars
    m["text_chars_per_page"] = round(chars / pages_checked) if pages_checked else 0
    rows.append(m); fields.update(m)

first = ["Filename", "sha256", "Title", "Author", "Creator", "Producer", "CreationDate", "ModDate",
         "Pages", "Tagged", "Form", "JavaScript", "Page rot", "PDF version", "File size",
         "font_count", "text_alnum_chars_p1_3", "text_chars_per_page", "pdfinfo_errors"]
cols = [c for c in first if c in fields] + sorted(fields - set(first))
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(f"Saved {len(rows)} PDFs to {out}")
