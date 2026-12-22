import json
import sqlite3
import sys

from llm import MODEL, generate_json
from prompt import build_prompt

number = sys.argv[1]

conn = sqlite3.connect("data/leetcode.db")
row = conn.execute(
    """
    SELECT p.title, s.code
    FROM problems p JOIN submissions s ON s.slug = p.slug
    WHERE s.code IS NOT NULL AND s.lang = 'java' AND p.frontend_id = ?
    """,
    (number,),
).fetchone()

if row is None:
    sys.exit(f"No Java solution stored for problem {number}")

title, code = row
print(f"===== {number}. {title} ({MODEL}) =====\n{code}\n")
print(json.dumps(generate_json(build_prompt(title, code)), indent=2, ensure_ascii=False))
