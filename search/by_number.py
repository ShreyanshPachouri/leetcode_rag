from psycopg.rows import dict_row

from pg import connect

BY_NUMBER = """
SELECT title, tags, frontend_id, difficulty, failed_attempts, total_attempts, summary, code
FROM solutions
WHERE frontend_id = ANY(%(numbers)s)
ORDER BY array_position(%(numbers)s, frontend_id)
"""

def by_number(numbers: list[str]) -> list[dict]:
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(BY_NUMBER, {"numbers": numbers}).fetchall()

BY_TITLE = """
SELECT title, tags, frontend_id, difficulty, failed_attempts, total_attempts, summary, code
FROM solutions
WHERE lower(title) = lower(%(title)s)
"""

def by_title(title: str) -> list[dict]:
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(BY_TITLE, {"title": title}).fetchall()

if __name__ == "__main__":
    for row in by_number(["2302", "209", "2958", "999999"]):
        print(f"{row['frontend_id']}. {row['title']}")