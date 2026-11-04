PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS documents (
    document_id TEXT PRIMARY KEY,
    original_filename TEXT NOT NULL,
    relative_path TEXT,
    file_size_bytes INTEGER CHECK (file_size_bytes IS NULL OR file_size_bytes >= 0),
    sha256 TEXT,
    document_type TEXT,
    date_start TEXT,
    date_end TEXT,
    date_basis TEXT,
    pdf_version TEXT,
    page_count INTEGER CHECK (page_count IS NULL OR page_count >= 0),
    title TEXT,
    author TEXT,
    creator TEXT,
    producer TEXT,
    metadata_quality TEXT CHECK (metadata_quality IS NULL OR metadata_quality IN ('complete', 'partial', 'missing', 'inconsistent', 'uncertain', 'not_assessed')),
    text_layer_status TEXT CHECK (text_layer_status IS NULL OR text_layer_status IN ('usable', 'partial', 'none', 'uncertain', 'not_tested')),
    ocr_needed INTEGER CHECK (ocr_needed IS NULL OR ocr_needed IN (0, 1)),
    sample_stratum TEXT,
    selection_reason TEXT,
    preservation_concerns TEXT,
    notes TEXT,
    assessed_on TEXT
);

CREATE TABLE IF NOT EXISTS extraction_runs (
    run_id INTEGER PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(document_id),
    tool_name TEXT NOT NULL,
    tool_version TEXT,
    command_or_settings TEXT,
    run_date TEXT,
    pages_tested TEXT,
    output_reference TEXT,
    outcome TEXT CHECK (outcome IS NULL OR outcome IN ('success', 'partial', 'failed', 'not_assessed')),
    quality_summary TEXT,
    error_notes TEXT
);

CREATE TABLE IF NOT EXISTS verification_checks (
    verification_id INTEGER PRIMARY KEY,
    run_id INTEGER NOT NULL REFERENCES extraction_runs(run_id),
    page_number INTEGER NOT NULL CHECK (page_number > 0),
    verification_method TEXT,
    verified_by TEXT,
    verified_on TEXT,
    result TEXT CHECK (result IS NULL OR result IN ('accurate', 'minor_errors', 'major_errors', 'unreadable', 'not_verified')),
    error_categories TEXT,
    observed_errors TEXT,
    sample_excerpt TEXT,
    uncertainty_notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);
CREATE INDEX IF NOT EXISTS idx_documents_dates ON documents(date_start, date_end);
CREATE INDEX IF NOT EXISTS idx_documents_text_status ON documents(text_layer_status);
CREATE INDEX IF NOT EXISTS idx_extraction_document ON extraction_runs(document_id);
CREATE INDEX IF NOT EXISTS idx_verification_run_page ON verification_checks(run_id, page_number);
