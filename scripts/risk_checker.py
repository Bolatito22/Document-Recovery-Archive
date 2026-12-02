#!/usr/bin/env python3
"""Risk-based verification checker (proof of concept).

Flags lines of extracted/OCR text that contain details a reviewer must check
first: dates, dollar amounts, phone numbers and legal citations.

Usage (from the repo root):
    python3 scripts/risk_checker.py                # all verified pages
    python3 scripts/risk_checker.py FILE.txt ...   # specific text files

Output: evidence/checker/flags.csv (one row per flagged line) and
        evidence/checker/page_summary.csv (one row per verified page).
Reads only; never changes extracted text or PDFs.
"""
import csv, glob, os, re, sys

MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
PATTERNS = {
    "date": [
        re.compile(rf"\b\S{{0,2}}\d{{0,2}}\s*{MONTH}\s+\S{{0,2}}\d{{1,2}}(?:st|nd|rd|th)?,?\s+(?:19|20)\d\d\b", re.I),
        re.compile(rf"\b{MONTH}\s+(?:19|20)\d\d\b", re.I),
        re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-](?:\d{2}|\d{4})\b"),
        re.compile(rf"\b\S?\d{{1,2}}\s+{MONTH}\s+(?:19|20)\d\d\b", re.I),
        re.compile(r"\b(?:19|20)\d\d\b"),
    ],
    "dollar": [re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?"), re.compile(r"\b\d{1,3}(?:,\d{3})+(?:\.\d\d)?\b")],
    "phone": [re.compile(r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b"), re.compile(r"\b1-8\d\d-\d{3}-\d{4}\b")],
    "citation": [
        re.compile(r"[§§]\s?\d+[\w.-]*"),
        re.compile(r"\b(?:Section|Sec\.|Chapter|Article|Schedule|Local Law|Part)\s+[\dIVXL]+[\w.-]*", re.I),
        # OCR often turns the section sign into a digit or letter: 'per 8168-22 of the Village Code'
        re.compile(r"\b\S?\d{2,3}-\d{1,3}\b(?=.{0,40}\b(?:Code|Law|Statute|Regulations?)\b)", re.I),
    ],
}

def flag_line(line):
    hits = []
    for kind, pats in PATTERNS.items():
        for p in pats:
            m = p.search(line)
            if m:
                hits.append((kind, m.group(0).strip()))
                break
    return hits

def check_text(text):
    out = []
    lines = [l for l in text.splitlines() if l.strip()]
    for i, l in enumerate(lines, 1):
        for kind, tok in flag_line(l):
            out.append((i, kind, tok, l.strip()))
    return out, len(lines)

def find_text(doc, method, page):
    num = doc.replace(".pdf", "")
    for d in glob.glob(f"evidence/extraction/*/{num}"):
        p = os.path.join(d, f"{method}_p{page}.txt")
        if os.path.exists(p):
            return p
    return None

def main():
    os.makedirs("evidence/checker", exist_ok=True)
    jobs = []
    if len(sys.argv) > 1:
        jobs = [(os.path.basename(os.path.dirname(f)) + ".pdf", "?", "?", f) for f in sys.argv[1:]]
    else:
        for vf in sorted(glob.glob("evidence/extraction/*/verified_pages_*.csv")):
            for r in csv.DictReader(open(vf, encoding="utf-8-sig")):
                f = find_text(r["doc_id"], r["method"], r["page"])
                if f: jobs.append((r["doc_id"], r["method"], r["page"], f))
                else: print("missing text file for", r["doc_id"], r["method"], r["page"], file=sys.stderr)
    fl = csv.writer(open("evidence/checker/flags.csv", "w", newline="", encoding="utf-8"), lineterminator="\n")
    fl.writerow(["doc_id", "method", "page", "line_no", "flag_type", "matched", "line_text"])
    sm = csv.writer(open("evidence/checker/page_summary.csv", "w", newline="", encoding="utf-8"), lineterminator="\n")
    sm.writerow(["doc_id", "method", "page", "lines", "flagged_lines", "flags_total", "date", "dollar", "phone", "citation"])
    for doc, method, page, f in jobs:
        hits, n = check_text(open(f, encoding="utf-8", errors="replace").read())
        for i, kind, tok, line in hits:
            fl.writerow([doc, method, page, i, kind, tok, line[:200]])
        kinds = [h[1] for h in hits]
        sm.writerow([doc, method, page, n, len({h[0] for h in hits}), len(hits)] + [kinds.count(k) for k in ("date", "dollar", "phone", "citation")])
    print(f"checked {len(jobs)} pages")

if __name__ == "__main__":
    main()
