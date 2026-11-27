#!/usr/bin/env python3
"""Stratified purposive (maximum-variation) sample of 30 PDFs from metadata_full.csv.
Usage: python3 select_sample.py metadata_full.csv sample_30.csv strata_summary.csv
Each file is assigned to exactly one stratum (first matching rule wins). Within a stratum,
files are spread across creation years (round-robin), and the order inside each year comes
from a seeded hash, so the same inputs always give the same 30 files."""
import csv, sys, hashlib, collections as C

SEED = "document-recovery-archive-2026"
src, out_sample, out_strata = sys.argv[1:4]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
title_counts = C.Counter(r["Title"] for r in rows)
hash_groups = C.defaultdict(list)
for r in rows: hash_groups[r["sha256"]].append(r["Filename"])

def key(fn): return hashlib.sha256(f"{SEED}:{fn}".encode()).hexdigest()
def year(r): return r["CreationDate"][:4] or "unknown"
def title_cond(r):
    t = r["Title"].strip()
    if not t: return "blank"
    return "repeated (shared by 5+ files)" if title_counts[r["Title"]] >= 5 else "unique"
def creator(r): return r["Creator"]

# Duplicate pair: one byte-identical group, chosen by seed (2 files)
dup_groups = sorted((g for g in hash_groups.values() if len(g) == 2), key=lambda g: key(g[0]))
dup_pick = set(dup_groups[0])

# (stratum name, rule, number to draw, reason shown in sample file)
STRATA = [
  ("duplicate_pair", lambda r: r["Filename"] in dup_pick, 2,
   "byte-identical duplicate (same SHA-256) - tests duplication/version control"),
  ("metadata_anomaly", lambda r: r["pdfinfo_errors"] == "yes" or not r["CreationDate"], 2,
   "pdfinfo error or missing creation date"),
  ("very_long", lambda r: int(r["Pages"]) > 150, 1,
   "very long document (>150 pages) - page-sample for extraction"),
  ("form_or_javascript", lambda r: r["Form"] != "none" or r["JavaScript"] == "yes", 3,
   "interactive form (XFA/AcroForm) or JavaScript - preservation risk"),
  ("scanned_no_text_layer", lambda r: int(r["font_count"]) == 0, 8,
   "no fonts = no text layer (likely scan) - needs OCR"),
  ("untagged_other_production", lambda r: r["Tagged"] == "no", 5,
   "untagged, born-digital, non-Word production (macOS, Distiller, Ghostscript, etc.)"),
  ("word_2007_2016", lambda r: any(v in creator(r) for v in ("Word 2007", "Word 2013", "Word 2016")), 4,
   "tagged Word export, older Office versions"),
  ("word_365", lambda r: "365" in creator(r) and "Word" in creator(r), 4,
   "tagged Word export, Office/Microsoft 365"),
  ("other_tagged", lambda r: True, 1,
   "other tagged production (Excel, PowerPoint, ArcMap, InDesign, PDFMaker...)"),
]

assigned = {}
for r in rows:
    for name, rule, n, reason in STRATA:
        if rule(r): assigned[r["Filename"]] = name; break

def spread_pick(members, n):
    """Round-robin across years; inside a year prefer a title condition not yet picked."""
    by_year = C.defaultdict(list)
    for r in sorted(members, key=lambda r: key(r["Filename"])): by_year[year(r)].append(r)
    years = sorted(by_year, key=lambda y: key(y))  # seeded year order
    picked, seen_tc = [], set()
    while len(picked) < n and any(by_year.values()):
        for y in years:
            if len(picked) >= n or not by_year[y]: continue
            pool = by_year[y]
            choice = next((r for r in pool if title_cond(r) not in seen_tc), pool[0])
            pool.remove(choice); picked.append(choice); seen_tc.add(title_cond(choice))
            if len(seen_tc) == 3: seen_tc = set()
    return picked

sample, summary = [], []
for name, rule, n, reason in STRATA:
    members = [r for r in rows if assigned[r["Filename"]] == name]
    # scanned stratum: keep the 8 non-rotated scans represented and at least 2 long scans
    if name == "scanned_no_text_layer":
        rot0 = [r for r in members if r["Page rot"] == "0"]
        longs = [r for r in members if r["Page rot"] != "0" and int(r["Pages"]) > 40]
        rest = [r for r in members if r not in rot0 and r not in longs]
        picks = spread_pick(rot0, 2) + spread_pick(longs, 2) + spread_pick(rest, n - 4)
    else:
        picks = spread_pick(members, n)
    summary.append({"stratum": name, "files_in_archive": len(members), "files_sampled": len(picks),
                    "selection_rule": reason})
    for r in picks:
        sample.append({"Filename": r["Filename"], "stratum": name, "reason": reason,
                       "creation_year": year(r), "pages": r["Pages"], "creator": r["Creator"],
                       "producer": r["Producer"], "tagged": r["Tagged"], "font_count": r["font_count"],
                       "page_rot": r["Page rot"], "form": r["Form"], "title_condition": title_cond(r),
                       "metadata_title": r["Title"], "sha256": r["sha256"]})

with open(out_sample, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(sample[0])); w.writeheader(); w.writerows(sample)
with open(out_strata, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
print(f"{len(sample)} files sampled from {len(rows)}")
