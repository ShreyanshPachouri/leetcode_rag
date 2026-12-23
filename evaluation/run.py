import json
import sys
import time
from pathlib import Path

sys.path.append("search")

from embed import embed
from metrics import K, score, technique_tags
from pg import connect

STATEMENTS = Path("data/statements.json")
VECTORS = Path("data/vectors_baseline.json")
BATCH = 50
DELAY = 65  # statements are long, so stay under the tokens-per-minute limit

QUERY = """
SELECT title, tags FROM solutions
WHERE slug != %(slug)s
ORDER BY embedding <=> %(vector)s::vector
LIMIT %(limit)s
"""


def get_vectors(texts: dict[str, str]) -> dict[str, list[float]]:
    vectors = json.loads(VECTORS.read_text()) if VECTORS.exists() else {}
    todo = [slug for slug in texts if slug not in vectors]
    for start in range(0, len(todo), BATCH):
        if start > 0:
            time.sleep(DELAY)
        batch = todo[start : start + BATCH]
        new = embed([texts[slug] for slug in batch], "RETRIEVAL_QUERY")
        vectors.update(zip(batch, new, strict=True))
        VECTORS.write_text(json.dumps(vectors))
        print(f"embedded {start + len(batch)}/{len(todo)}")
    return vectors


if __name__ == "__main__":
    statements = json.loads(STATEMENTS.read_text(encoding="utf-8"))

    with connect() as conn:
        missing = conn.execute(
            "SELECT COUNT(*) FROM solutions WHERE embedding IS NULL"
        ).fetchone()[0]
        if missing:
            raise SystemExit(f"{missing} solutions have no embedding. Run embed_all.py first.")

        wanted = {}
        for slug, tags in conn.execute(
            "SELECT slug, tags FROM solutions WHERE slug = ANY(%s)", (list(statements),)
        ):
            if technique_tags(tags):
                wanted[slug] = technique_tags(tags)

    vectors = get_vectors({slug: statements[slug] for slug in wanted})

    scores = {}
    with connect() as conn:
        for slug in wanted:
            rows = conn.execute(
                QUERY, {"slug": slug, "vector": vectors[slug], "limit": K}
            ).fetchall()
            scores[slug] = score(wanted[slug], [technique_tags(tags) for _, tags in rows])
            if scores[slug]["hit"] == 0:
                print(f"\nMISS {slug} {sorted(wanted[slug])}")
                for title, tags in rows:
                    print(f"     {title} {tags}")

    print(f"\n{len(scores)} problems scored")
    for name in ("hit", "precision", "mrr"):
        print(f"{name:10} {sum(s[name] for s in scores.values()) / len(scores):.2f}")