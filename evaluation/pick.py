import json
import random
import sqlite3
from collections import Counter
from pathlib import Path

OUT = Path("evaluation/heldout.json")
COUNT = 100
SEED = 7
# used as examples in the summary prompt
EXCLUDE = {
    "find-all-lonely-numbers-in-the-array",
    "valid-mountain-array",
    "number-of-islands",
}

if __name__ == "__main__":
    if OUT.exists():
        raise SystemExit(f"{OUT} already exists. Delete it only if you want a new set.")

    conn = sqlite3.connect("data/leetcode.db")
    rows = conn.execute(
        """
        SELECT p.slug, p.difficulty, p.tags
        FROM problems p JOIN summaries m ON m.slug = p.slug
        ORDER BY p.slug
        """
    ).fetchall()
    pool = [row for row in rows if row[0] not in EXCLUDE and json.loads(row[2])]
    picked = random.Random(SEED).sample(pool, COUNT)

    OUT.write_text(json.dumps(sorted(row[0] for row in picked), indent=2), encoding="utf-8")

    print(f"picked {len(picked)} of {len(pool)}")
    print("all:   ", Counter(row[1] for row in pool))
    print("picked:", Counter(row[1] for row in picked))
    print("tags:  ", Counter(tag for row in picked for tag in json.loads(row[2])).most_common(12))