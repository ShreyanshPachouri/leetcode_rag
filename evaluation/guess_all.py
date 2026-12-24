import json
import sys
import time
from pathlib import Path

sys.path.append("enrichment")

from guess import guess
from llm import MODEL

STATEMENTS = Path("data/statements.json")
GUESSES = Path("data/guesses.json")
DELAY = 5  # seconds between calls, about 12 per minute

if __name__ == "__main__":
    statements = json.loads(STATEMENTS.read_text(encoding="utf-8"))
    guesses = json.loads(GUESSES.read_text(encoding="utf-8")) if GUESSES.exists() else {}
    todo = [slug for slug in statements if slug not in guesses]
    print(f"{len(todo)} statements to guess with {MODEL}")

    for i, slug in enumerate(todo, start=1):
        try:
            guesses[slug] = guess(statements[slug]).model_dump()
            GUESSES.write_text(json.dumps(guesses, indent=2), encoding="utf-8")
            print(f"[{i}/{len(todo)}] ok     {slug} {guesses[slug]['techniques']}")
        except Exception as e:
            print(f"[{i}/{len(todo)}] ERROR  {slug}: {type(e).__name__}: {str(e)[:200]}")
            if getattr(e, "code", None) == 429:
                print("Rate limit reached. Progress is saved, rerun later.")
                break
        time.sleep(DELAY)

    print(f"\n{len(guesses)} of {len(statements)} guesses saved")