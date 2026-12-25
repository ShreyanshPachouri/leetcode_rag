import json
import sys
import time
from pathlib import Path

sys.path.append("search")

from embed import embed
from embed_all import to_text
from metrics import K, score, technique_tags
from pg import connect
from bm25 import to_words

STATEMENTS = Path("data/statements.json")
GUESSES = Path("data/guesses.json")
BATCH = 50
DELAY = 65  # statements are long, so stay under the tokens-per-minute limit

VECTOR = """
SELECT title, tags FROM solutions
WHERE slug != %(slug)s
ORDER BY embedding <=> %(vector)s::vector
LIMIT %(limit)s
"""

KEYWORD = """
SELECT title, tags FROM solutions
WHERE slug != %(slug)s
ORDER BY words <@> to_bm25query(to_tsvector('english', %(words)s::text), 'solutions_bm25')
LIMIT %(limit)s
"""

# each list gives a solution 1 / (60 + its place), so agreeing lists win
HYBRID = """
WITH by_meaning AS (
    SELECT slug, row_number() OVER (ORDER BY embedding <=> %(vector)s::vector) AS place
    FROM solutions
    WHERE slug != %(slug)s
    ORDER BY place
    LIMIT 50
),
by_words AS (
    SELECT slug, row_number() OVER (
        ORDER BY words <@> to_bm25query(to_tsvector('english', %(words)s::text), 'solutions_bm25')
    ) AS place
    FROM solutions
    WHERE slug != %(slug)s
    ORDER BY place
    LIMIT 50
)
SELECT title, tags
FROM by_meaning m
FULL JOIN by_words w USING (slug)
JOIN solutions USING (slug)
ORDER BY coalesce(1.0 / (60 + m.place), 0) + coalesce(1.0 / (60 + w.place), 0) DESC, slug
LIMIT %(limit)s
"""

# mode: (text to search with, how to search)
MODES = {
    "baseline": ("baseline", VECTOR),
    "guess": ("guess", VECTOR),
    "keyword": ("guess", KEYWORD),
    "hybrid": ("guess", HYBRID),
}

def get_vectors(texts: dict[str, str], path: Path) -> dict[str, list[float]]:
    vectors = json.loads(path.read_text()) if path.exists() else {}
    todo = [slug for slug in texts if slug not in vectors]
    for start in range(0, len(todo), BATCH):
        if start > 0:
            time.sleep(DELAY)
        batch = todo[start : start + BATCH]
        new = embed([texts[slug] for slug in batch], "RETRIEVAL_QUERY")
        vectors.update(zip(batch, new, strict=True))
        path.write_text(json.dumps(vectors))
        print(f"embedded {start + len(batch)}/{len(todo)}")
    return vectors


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    
    if mode not in MODES:
        raise SystemExit(f"Unknown mode: {mode}. Use one of: {', '.join(MODES)}")
    
    source, query = MODES[mode]

    guesses = json.loads(GUESSES.read_text(encoding="utf-8"))
    if source == "baseline":
        texts = json.loads(STATEMENTS.read_text(encoding="utf-8"))
    else:
        texts = {slug: to_text(guess) for slug, guess in guesses.items()}
    
    with connect() as conn:
        missing = conn.execute(
            "SELECT COUNT(*) FROM solutions WHERE embedding IS NULL"
        ).fetchone()[0]
        if missing:
            raise SystemExit(f"{missing} solutions have no embedding. Run embed_all.py first.")

        wanted = {}
        for slug, tags in conn.execute(
            "SELECT slug, tags FROM solutions WHERE slug = ANY(%s)", (list(texts),)
        ):
            if technique_tags(tags):
                wanted[slug] = technique_tags(tags)

    vectors = get_vectors(
        {slug: texts[slug] for slug in wanted}, Path(f"data/vectors_{source}.json")
    )

    scores = {}
    
    with connect() as conn:
        for slug in wanted:
            params = {
                "slug": slug,
                "vector": vectors[slug],
                "words": to_words(guesses[slug]),
                "limit": K,
            }

            rows = conn.execute(query, params).fetchall()
            scores[slug] = score(wanted[slug], [technique_tags(tags) for _, tags in rows])
            if scores[slug]["hit"] == 0:
                print(f"\nMISS {slug} {sorted(wanted[slug])}")
                for title, tags in rows:
                    print(f"     {title} {tags}")

    print(f"\n{mode}: {len(scores)} problems scored")
    for name in ("hit", "precision", "mrr"):
        print(f"{name:10} {sum(s[name] for s in scores.values()) / len(scores):.2f}")