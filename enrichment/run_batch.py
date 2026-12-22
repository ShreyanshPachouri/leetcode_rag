import sqlite3
import time

from llm import MODEL, generate_json
from prompt import build_prompt
from summary import Summary

DELAY = 5  # seconds between calls, about 12 per minute
MAX_ERRORS_IN_A_ROW = 5

conn = sqlite3.connect("data/leetcode.db")
conn.execute(
    """
    CREATE TABLE IF NOT EXISTS summaries (
        slug       TEXT PRIMARY KEY REFERENCES problems(slug),
        summary    TEXT NOT NULL,
        model      TEXT NOT NULL,
        created_at INTEGER NOT NULL
    )
    """
)

todo = conn.execute(
    """
    SELECT p.slug, p.title, s.code
    FROM problems p JOIN submissions s ON s.slug = p.slug
    WHERE s.code IS NOT NULL AND s.lang = 'java'
      AND p.slug NOT IN (SELECT slug FROM summaries)
    ORDER BY p.slug
    """
).fetchall()
print(f"{len(todo)} problems to summarise")

errors_in_a_row = 0
for i, (slug, title, code) in enumerate(todo, start=1):
    try:
        answer = generate_json(build_prompt(title, code))
        summary = Summary.model_validate(answer)
        with conn:
            conn.execute(
                "INSERT INTO summaries (slug, summary, model, created_at) VALUES (?, ?, ?, ?)",
                (slug, summary.model_dump_json(), MODEL, int(time.time())),
            )
        errors_in_a_row = 0
        print(f"[{i}/{len(todo)}] ok     {slug} {summary.techniques}")
    except Exception as e:
        errors_in_a_row += 1
        print(f"[{i}/{len(todo)}] ERROR  {slug}: {type(e).__name__}: {str(e)[:200]}")
        if getattr(e, "code", None) == 429:
            print("Rate limit reached. Progress is saved, rerun later.")
            break
        if errors_in_a_row >= MAX_ERRORS_IN_A_ROW:
            print("Too many errors in a row. Progress is saved, rerun later.")
            break
    time.sleep(DELAY)

done = conn.execute("SELECT COUNT(*) FROM summaries").fetchone()[0]
print(f"\n{done} summaries saved in total")