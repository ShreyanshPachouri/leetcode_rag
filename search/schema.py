from pg import connect

SCHEMA = """
CREATE TABLE IF NOT EXISTS solutions (
    slug            TEXT PRIMARY KEY,
    frontend_id     TEXT NOT NULL,
    title           TEXT NOT NULL,
    difficulty      TEXT NOT NULL,
    tags            TEXT[] NOT NULL,
    failed_attempts INTEGER NOT NULL,
    summary         JSONB NOT NULL,
    code            TEXT NOT NULL,
    embedding       vector(768)
);
ALTER TABLE solutions ADD COLUMN IF NOT EXISTS total_attempts INTEGER;
"""

if __name__ == "__main__":
    with connect() as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute(SCHEMA)
        rows = conn.execute(
            """
            SELECT column_name, udt_name FROM information_schema.columns
            WHERE table_name = 'solutions' ORDER BY ordinal_position
            """
        ).fetchall()
        for name, kind in rows:
            print(f"{name:16} {kind}")