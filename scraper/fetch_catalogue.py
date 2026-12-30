import sys

from fetch_problems import fetch_all

sys.path.append("search")

from pg import connect

SCHEMA = """
CREATE TABLE IF NOT EXISTS catalogue (
    slug        TEXT PRIMARY KEY,
    frontend_id TEXT NOT NULL,
    title       TEXT NOT NULL,
    difficulty  TEXT NOT NULL,
    tags        TEXT[] NOT NULL,
    solved      BOOLEAN NOT NULL,
    premium     BOOLEAN NOT NULL
)
"""

WRITE = """
INSERT INTO catalogue (slug, frontend_id, title, difficulty, tags, solved, premium)
VALUES (%s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (slug) DO UPDATE SET
    frontend_id = EXCLUDED.frontend_id,
    title = EXCLUDED.title,
    difficulty = EXCLUDED.difficulty,
    tags = EXCLUDED.tags,
    solved = EXCLUDED.solved,
    premium = EXCLUDED.premium
"""

def to_row(q: dict) -> tuple:
    return (
        q["titleSlug"],
        q["frontendQuestionId"],
        q["title"],
        q["difficulty"],
        [tag["name"] for tag in q["topicTags"]],
        q["status"] == "ac",
        q["paidOnly"],
    )

if __name__ == "__main__":
    rows = [to_row(q) for q in fetch_all({})]
    with connect() as conn:
        conn.execute(SCHEMA)
        conn.cursor().executemany(WRITE, rows)
        total, solved, premium = conn.execute(
            """
            SELECT count(*), count(*) FILTER (WHERE solved), count(*) FILTER (WHERE premium)
            FROM catalogue
            """
        ).fetchone()
    print(f"{total} problems, {solved} solved, {premium} premium")