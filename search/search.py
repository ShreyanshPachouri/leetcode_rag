import sys
from pathlib import Path

sys.path.append("enrichment")

from embed import embed
from embed_all import to_text
from guess import guess
from pg import connect
from summary import Guess

QUERY = """
SELECT frontend_id, title, difficulty, summary, embedding <=> %(vector)s::vector AS distance
FROM solutions
WHERE embedding IS NOT NULL
ORDER BY distance
LIMIT %(limit)s
"""

def search(text: str, limit: int = 5) -> list[tuple]:
    vector = embed([text], "RETRIEVAL_QUERY")[0]
    with connect() as conn:
        return conn.execute(QUERY, {"vector": vector, "limit": limit}).fetchall()

def find_similar(statement: str, limit: int = 5) -> tuple[Guess, list[tuple]]:
    guessed = guess(statement)
    return guessed, search(to_text(guessed.model_dump()), limit)

if __name__ == "__main__":
    statement = Path(sys.argv[1]).read_text(encoding="utf-8")
    guessed, results = find_similar(statement)
    print(f"Guess: {', '.join(guessed.techniques)}\n{guessed.key_insight}\n")
    for number, title, difficulty, summary, distance in results:
        print(f"{distance:.3f}  {number}. {title} ({difficulty})")
        print(f"       {', '.join(summary['techniques'])}")