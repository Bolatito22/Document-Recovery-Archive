#!/usr/bin/env python3
"""Build the team inventory (inventory/archive_audit.sqlite) from inventory/schema.sql and the CSV records.

Run from the repository root:  python3 inventory/build_inventory.py
Reads:
  inventory/sample/metadata_full.csv, sample_30.csv, assignments.csv  (pdfinfo/pdffonts output and the sample)
  evidence/extraction/<person>/content_reviews_<person>.csv          (reviewer's findings per document)
  evidence/extraction/<person>/extraction_log.csv                     (each extraction test)
  evidence/extraction/<person>/verified_pages_<person>.csv, errors_<person>.csv  (hand verification)
Writes: inventory/archive_audit.sqlite and CSV exports of each table (inventory/documents.csv, ...).
The database is rebuilt from scratch each time, so teammates add CSVs and re-run; no binary merges.
If the folder is on a synced drive where SQLite cannot lock files ("disk I/O error"), the database is
built in a temporary folder and copied in."""
import csv, glob, os, shutil, sqlite3, tempfile, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, "inventory")
def rd(p): return list(csv.DictReader(open(p, encoding="utf-8-sig")))
def blank(v): v = (v or "").strip(); return v or None

meta = {r["Filename"]: r for r in rd(os.path.join(INV, "sample", "metadata_full.csv"))}
sample = rd(os.path.join(INV, "sample", "sample_30.csv"))
assign = {r["doc_id"]: r["assigned_to"] for r in rd(os.path.join(INV, "sample", "assignments.csv"))}
reviews, logs, verif, errors = {}, [], [], collections.defaultdict(list)
for person_dir in sorted(glob.glob(os.path.join(ROOT, "evidence", "extraction", "*"))):
    for f in glob.glob(os.path.join(person_dir, "content_reviews_*.csv")):
        if "DRAFT" not in f: reviews.update({r["doc_id"]: r for r in rd(f)})
    if os.path.exists(os.path.join(person_dir, "extraction_log.csv")): logs += rd(os.path.join(person_dir, "extraction_log.csv"))
    for f in glob.glob(os.path.join(person_dir, "verified_pages_*.csv")): verif += rd(f)
    for f in glob.glob(os.path.join(person_dir, "errors_*.csv")):
        for r in rd(f): errors[(r["doc_id"], r["method"], r["page"])].append(r)

tmpdir = tempfile.mkdtemp(); tmpdb = os.path.join(tmpdir, "archive_audit.sqlite")
db = sqlite3.connect(tmpdb); db.executescript(open(os.path.join(INV, "schema.sql")).read())

# documents ------------------------------------------------------------------
hash_count = collections.Counter(m["sha256"] for m in meta.values())
def metadata_quality(rv):
    if not rv: return "not_assessed"
    s = [rv["title_status"], rv["author_status"], rv["date_status"]]
    if "inconsistent" in s: return "inconsistent"
    if all(x == "reliable" for x in s): return "complete"
    if all(x == "missing" for x in s): return "missing"
    if "unverifiable" in s: return "uncertain"
    return "partial"
for s in sample:
    fn = s["Filename"]; m = meta[fn]; rv = reviews.get(fn)
    concerns = []
    if hash_count[m["sha256"]] > 1:
        concerns.append("duplicate (same SHA-256 as " + ", ".join(k for k, v in meta.items() if v["sha256"] == m["sha256"] and k != fn) + ")")
    if int(m["font_count"]) == 0: concerns.append("no text layer")
    if m["Form"] == "XFA": concerns.append("obsolete XFA form")
    if m["JavaScript"] == "yes": concerns.append("JavaScript")
    if m["Page rot"] != "0": concerns.append("pages stored rotated " + m["Page rot"])
    if not m["Title"].strip(): concerns.append("no embedded title")
    if rv and "inconsistent" in (rv["title_status"], rv["author_status"], rv["date_status"]): concerns.append("misleading embedded metadata")
    if m["pdfinfo_errors"] == "yes": concerns.append("pdfinfo reports errors")
    concerns.append("numeric filename only")
    content_date = blank(rv["content_date"]) if rv else None
    if content_date: basis = "document content (reviewer); embedded CreationDate " + (m["CreationDate"] or "none")
    elif rv: basis = "no date in document content; embedded CreationDate " + (m["CreationDate"] or "none") + " (unverified)"
    else: basis = "not assessed; embedded CreationDate " + (m["CreationDate"] or "none")
    if rv: text = rv["text_layer"]; ocr = int(rv["needs_ocr"])
    else: text = "none" if int(m["font_count"]) == 0 else "not_tested"; ocr = 1 if int(m["font_count"]) == 0 else None
    notes = "; ".join(x for x in [f"Assigned to {assign[fn]}",
                                  ("Actual title: " + rv["actual_title"]) if rv and rv["actual_title"] else "",
                                  ("Issuing body: " + rv["issuing_body"]) if rv and rv["issuing_body"] else "",
                                  ("Metadata title/author/date: " + "/".join([rv["title_status"], rv["author_status"], rv["date_status"]])) if rv else "",
                                  rv["notes"] if rv else ""] if x)
    db.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
        fn, fn, fn, int(m["File size"].split()[0]), m["sha256"], blank(rv["document_type"]) if rv else None,
        content_date, content_date, basis, m["PDF version"], int(m["Pages"]), blank(m["Title"]), blank(m["Author"]),
        blank(m["Creator"]), blank(m["Producer"]), metadata_quality(rv), text, ocr, s["stratum"], s["reason"],
        "; ".join(concerns), notes, (rv["review_date"] if rv and rv["review_date"] else None)))

# extraction runs + verification -------------------------------------------------
vmap = {(v["doc_id"], v["method"]): v for v in verif}
outcome = {"usable as is": "success", "usable with fixes": "partial", "unusable": "failed"}
for r in logs:
    v = vmap.get((r["doc_id"], r["method"]))
    summary = (f"Verified p{v['page']}: {v['error_count']} errors in ~{v['words_on_page']} words; rated '{v['overall_quality']}' by {v['verified_by']}") if v else None
    cur = db.execute("INSERT INTO extraction_runs (document_id, tool_name, tool_version, command_or_settings, run_date, pages_tested, "
                     "output_reference, outcome, quality_summary, error_notes) VALUES (?,?,?,?,?,?,?,?,?,?)",
                     (r["doc_id"], r["method"], r["tool_version"], r["command"], r["run_date"], r["pages_extracted"], r["output_path"],
                      outcome.get(v["overall_quality"], "not_assessed") if v else "not_assessed", summary, blank(r["notes"])))
    if v:
        errs = errors.get((v["doc_id"], v["method"], v["page"]), [])
        serious = sum(e["severity"] == "changes meaning" for e in errs)
        structural = any(e["error_type"] == "table/columns" and e["severity"] == "changes meaning" for e in errs)
        if not errs: result = "accurate"
        elif v["overall_quality"] == "unusable" and structural: result = "unreadable"
        elif serious: result = "major_errors"
        else: result = "minor_errors"
        db.execute("INSERT INTO verification_checks (run_id, page_number, verification_method, verified_by, verified_on, result, "
                   "error_categories, observed_errors, sample_excerpt, uncertainty_notes) VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (cur.lastrowid, int(v["page"]),
                    "Full-page comparison of extracted text with the rendered page; suspected errors pre-flagged by Claude, each confirmed or rejected by the reviewer",
                    v["verified_by"], v["verified_date"], result,
                    "; ".join(sorted({e["error_type"] for e in errs})) or None,
                    f"{len(errs)} errors ({serious} change meaning); details in errors_{v['verified_by'].lower()}.csv" if errs else None,
                    None, blank(v["notes"])))
db.commit()

# exports ---------------------------------------------------------------------
for table in ("documents", "extraction_runs", "verification_checks"):
    cur = db.execute(f"SELECT * FROM {table}")
    with open(os.path.join(INV, f"{table}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow([c[0] for c in cur.description]); w.writerows(cur.fetchall())
counts = {t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("documents", "extraction_runs", "verification_checks")}
db.close(); shutil.copy(tmpdb, os.path.join(INV, "archive_audit.sqlite")); shutil.rmtree(tmpdir)
print("Built inventory/archive_audit.sqlite:", counts)
