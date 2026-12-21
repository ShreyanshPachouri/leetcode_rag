SCHEMA = """
CREATE TABLE IF NOT EXISTS problems (
    slug          TEXT PRIMARY KEY,
    frontend_id   TEXT,
    title         TEXT,
    difficulty    TEXT,
    tags          TEXT,
    scrape_status TEXT NOT NULL DEFAULT 'pending',
    error         TEXT,
    scraped_at    INTEGER
);

CREATE TABLE IF NOT EXISTS submissions (
    id        INTEGER PRIMARY KEY,
    slug      TEXT NOT NULL REFERENCES problems(slug),
    status    TEXT,
    lang      TEXT,
    timestamp INTEGER,
    runtime   TEXT,
    memory    TEXT,
    code      TEXT
);

CREATE INDEX IF NOT EXISTS idx_submissions_slug ON submissions(slug);
"""