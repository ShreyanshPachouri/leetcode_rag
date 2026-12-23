import sys
from pathlib import Path

from embed import embed
from pg import connect

QUERY = """
SELECT frontend_id, title, difficulty, summary, embedding <=> %(vector)s::vector AS distance
FROM solutions
WHERE embedding IS NOT NULL
ORDER BY distance
LIMIT %(limit)s
"""

def search(statement: str, limit: int = 5) -> list[tuple]:
    vector = embed([statement], "RETRIEVAL_QUERY")[0]
    with connect() as conn:
        return conn.execute(QUERY, {"vector": vector, "limit": limit}).fetchall()


if __name__ == "__main__":
    statement = Path(sys.argv[1]).read_text(encoding="utf-8")
    for number, title, difficulty, summary, distance in search(statement):
        print(f"{distance:.3f}  {number}. {title} ({difficulty})")
        print(f"       {', '.join(summary['techniques'])}")