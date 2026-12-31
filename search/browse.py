from psycopg.rows import dict_row

from pg import connect
from hybrid import FILTERS

BROWSE = f"""
SELECT title, tags, frontend_id, difficulty, failed_attempts, total_attempts, summary, code
FROM solutions
WHERE {FILTERS}
ORDER BY failed_attempts DESC, slug
LIMIT %(limit)s
"""

def browse(
    difficulty: str | None = None, tag: str | None = None, min_failed: int = 0, limit: int = 20
) -> list[dict]:
    params = {"difficulty": difficulty, "tag": tag, "min_failed": min_failed, "limit": limit}
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(BROWSE, params).fetchall()

if __name__ == "__main__":
    for row in browse("Medium", "Graph Theory", min_failed=3):
        print(f"{row['failed_attempts']} failed  {row['frontend_id']}. {row['title']}")
    print("\nno filters:", len(browse(limit=5000)))
    print("only Hard:", len(browse("Hard", limit=5000)))
    print("only 3+ failed:", len(browse(min_failed=3, limit=5000)))