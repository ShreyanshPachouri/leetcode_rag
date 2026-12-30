from psycopg.rows import dict_row

from pg import connect

UNSOLVED = """
SELECT frontend_id, title, difficulty, tags
FROM catalogue
WHERE NOT solved
  AND NOT premium
  AND %(tag)s = ANY(tags)
  AND (%(difficulty)s::text IS NULL OR difficulty = %(difficulty)s)
ORDER BY array_position(ARRAY['Easy', 'Medium', 'Hard'], difficulty), frontend_id::int
LIMIT %(limit)s
"""

def unsolved(tag: str, difficulty: str | None = None, limit: int = 15) -> list[dict]:
    params = {"tag": tag, "difficulty": difficulty, "limit": limit}
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(UNSOLVED, params).fetchall()

if __name__ == "__main__":
    for tag in ["Bitmask", "Dynamic Programming"]:
        print(tag)
        for row in unsolved(tag, limit=8):
            print(f"  {row['frontend_id']}. {row['title']} ({row['difficulty']})")