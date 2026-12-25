import json
import random
import sqlite3

from pick import EXCLUDE, OUT

COUNT = 300
SEED = 8

if __name__ == "__main__":
    old = json.loads(OUT.read_text(encoding="utf-8"))
    if len(old) != 100:
        raise SystemExit(f"Expected the original 100 problems, found {len(old)}.")

    conn = sqlite3.connect("data/leetcode.db")
    rows = conn.execute(
        """
        SELECT p.slug, p.tags FROM problems p JOIN summaries m ON m.slug = p.slug
        ORDER BY p.slug
        """
    ).fetchall()
    skip = EXCLUDE | set(old)
    pool = [slug for slug, tags in rows if slug not in skip and json.loads(tags)]
    new = random.Random(SEED).sample(pool, COUNT)

    OUT.write_text(json.dumps(sorted(old + new), indent=2), encoding="utf-8")
    print(f"kept {len(old)}, added {len(new)}, total {len(old) + len(new)}")