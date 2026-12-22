import json
import random
import sqlite3
import sys
import time

from examples import EXAMPLES
from llm import generate_json
from prompt import build_prompt
from summary import Summary

SAMPLE = {"Easy": 2, "Medium": 6, "Hard": 2}
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 42
OUTPUT = f"data/sample_seed{SEED}.txt"

rng = random.Random(SEED)  # same seed: the same 10 problems
used = {ex["title"] for ex in EXAMPLES}
conn = sqlite3.connect("data/leetcode.db")

picked = []
for difficulty, count in SAMPLE.items():
    rows = conn.execute(
        """
        SELECT p.frontend_id, p.title, p.difficulty, s.code
        FROM problems p JOIN submissions s ON s.slug = p.slug
        WHERE s.code IS NOT NULL AND s.lang = 'java' AND p.difficulty = ?
        ORDER BY p.slug
        """,
        (difficulty,),
    ).fetchall()
    rows = [r for r in rows if r[1] not in used]
    picked += rng.sample(rows, count)

valid = 0
with open(OUTPUT, "w", encoding="utf-8") as f:
    for number, title, difficulty, code in picked:
        answer = None
        try:
            answer = generate_json(build_prompt(title, code))
            answer = Summary.model_validate(answer).model_dump()
            valid += 1
            status = "valid"
        except Exception as e:
            status = f"FAILED: {type(e).__name__}: {e}"
        print(f"{number}. {title} ({difficulty}): {status}")
        if answer:
            print("   ", answer.get("techniques") if isinstance(answer, dict) else answer)
        f.write(f"===== {number}. {title} ({difficulty}) =====\n{code}\n\n{status}\n")
        f.write(json.dumps(answer, indent=2, ensure_ascii=False) + "\n\n")
        f.flush()
        time.sleep(5)  # stay under the requests-per-minute limit

print(f"\n{valid}/{len(picked)} valid. Full output: {OUTPUT}")
