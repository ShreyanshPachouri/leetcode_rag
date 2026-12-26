import sys
from pathlib import Path

sys.path.append("enrichment")

from bm25 import to_words
from embed import embed
from embed_all import to_text
from guess import guess
from hybrid import HYBRID, NO_FILTERS
from pg import connect
from summary import Guess
from psycopg.rows import dict_row

def search(text: str, words: str, limit: int = 5, hide: str = "", filters: dict = NO_FILTERS) -> list[dict]:
    params = {
        **filters,
        "slug": hide,  # a solved problem must not find itself when we test with it
        "vector": embed([text], "RETRIEVAL_QUERY")[0],
        "words": words,
        "limit": limit,
    }
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(HYBRID, params).fetchall()

def find_similar(statement: str, limit: int = 5, hide: str = "") -> tuple[Guess, list[dict]]:
    guessed = guess(statement)
    summary = guessed.model_dump()
    return guessed, search(to_text(summary), to_words(summary), limit, hide)

if __name__ == "__main__":
    statement = Path(sys.argv[1]).read_text(encoding="utf-8")
    guessed, results = find_similar(statement)
    print(f"Guess: {', '.join(guessed.techniques)}\n{guessed.key_insight}\n")
    for row in results:
        print(f"{row['frontend_id']}. {row['title']} ({row['difficulty']})")
        print(f"     {', '.join(row['summary']['techniques'])}")