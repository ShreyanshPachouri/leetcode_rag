import json
import sqlite3

from pg import connect

READ = """
SELECT p.slug, p.frontend_id, p.title, p.difficulty, p.tags,
       (SELECT COUNT(*) FROM submissions f
       WHERE f.slug = p.slug AND f.status != 'Accepted'),
       (SELECT COUNT(*) FROM submissions a WHERE a.slug = p.slug),
       m.summary, s.code
FROM summaries m
JOIN problems p ON p.slug = m.slug
JOIN submissions s ON s.slug = m.slug AND s.code IS NOT NULL
"""

WRITE = """
INSERT INTO solutions
    (slug, frontend_id, title, difficulty, tags, failed_attempts, total_attempts, summary, code)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (slug) DO UPDATE SET
    tags = EXCLUDED.tags,
    failed_attempts = EXCLUDED.failed_attempts,
    total_attempts = EXCLUDED.total_attempts,
    code = EXCLUDED.code,
    embedding = CASE WHEN solutions.summary = EXCLUDED.summary
                     THEN solutions.embedding END,
    summary = EXCLUDED.summary
"""

if __name__ == "__main__":
    source = sqlite3.connect("data/leetcode.db")
    rows = []
    for slug, number, title, difficulty, tags, failed, total, summary, code in source.execute(READ):
        rows.append((slug, number, title, difficulty, json.loads(tags), failed, total, summary, code))
    print(f"{len(rows)} rows read from SQLite")

    with connect() as conn:
        conn.cursor().executemany(WRITE, rows)
        total, embedded = conn.execute(
            "SELECT COUNT(*), COUNT(embedding) FROM solutions"
        ).fetchone()
    print(f"{total} rows in Postgres, {embedded} with an embedding")