from pg import connect

SETUP = [
    "CREATE EXTENSION IF NOT EXISTS lakebase_text",
    """
    ALTER TABLE solutions ADD COLUMN IF NOT EXISTS words tsvector
    GENERATED ALWAYS AS (
        to_tsvector('english', summary->>'techniques')
        || to_tsvector('english', summary->>'key_insight')
        || to_tsvector('english', summary->>'signals')
    ) STORED
    """,
    "CREATE INDEX IF NOT EXISTS solutions_bm25 ON solutions USING lakebase_bm25 (words)",
]

# scores are negative: the lowest is the best match
BM25 = """
SELECT title, words <@> to_bm25query(
    to_tsvector('english', %(words)s::text), 'solutions_bm25'
) AS score
FROM solutions
ORDER BY score
LIMIT %(limit)s
"""
def to_words(summary: dict) -> str:
    return " ".join([*summary["techniques"], summary["key_insight"], *summary["signals"]])

if __name__ == "__main__":
    with connect() as conn:
        print("Postgres", conn.execute("SHOW server_version").fetchone()[0])
        for sql in SETUP:
            conn.execute(sql)
    print("column and index ready\n")

    with connect() as conn:
        params = {"words": "combinatorics factorial permutations", "limit": 5}
        for title, score in conn.execute(BM25, params):
            print(f"{score:.2f}  {title}")