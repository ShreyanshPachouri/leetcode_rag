from psycopg.rows import dict_row

from pg import connect

STRUGGLED = """
WITH usual AS (
    SELECT difficulty, avg(failed_attempts) AS failed
    FROM solutions
    GROUP BY difficulty
)
SELECT tag,
       count(*) AS solved,
       round(avg(s.failed_attempts - usual.failed), 2)::float AS extra_failed
FROM solutions s
JOIN usual USING (difficulty)
CROSS JOIN unnest(s.tags) AS tag
GROUP BY tag
HAVING count(*) >= %(min_solved)s
ORDER BY extra_failed DESC, tag
LIMIT %(limit)s
"""

def struggled_topics(min_solved: int = 10, limit: int = 10) -> list[dict]:
    params = {"min_solved": min_solved, "limit": limit}
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(STRUGGLED, params).fetchall()

AVOIDED = """
SELECT tag,
       count(*) FILTER (WHERE solved) AS solved,
       count(*) AS available,
       round(100.0 * count(*) FILTER (WHERE solved) / count(*))::int AS percent,
       count(*) FILTER (WHERE solved AND difficulty = 'Hard') AS hard_solved,
       count(*) FILTER (WHERE difficulty = 'Hard') AS hard_available
FROM catalogue
CROSS JOIN unnest(tags) AS tag
WHERE NOT premium and tag != 'Database'
GROUP BY tag
HAVING count(*) >= %(min_available)s
ORDER BY count(*) FILTER (WHERE solved)::float / count(*), tag
LIMIT %(limit)s
"""

def avoided_topics(min_available: int = 20, limit: int = 10) -> list[dict]:
    params = {"min_available": min_available, "limit": limit}
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(AVOIDED, params).fetchall()

if __name__ == "__main__":
    print("STRUGGLED")
    for row in struggled_topics():
        print(f"{row['extra_failed']:+.2f}  {row['tag']} ({row['solved']} solved)")

    print("\nAVOIDED")
    for row in avoided_topics():
        print(
            f"{row['percent']:3}%  {row['tag']} ({row['solved']}/{row['available']}, "
            f"Hard {row['hard_solved']}/{row['hard_available']})"
        )