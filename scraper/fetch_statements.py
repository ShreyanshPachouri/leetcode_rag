import html
import json
import re
from pathlib import Path

from client import gql

HELDOUT = Path("evaluation/heldout.json")
OUT = Path("data/statements.json")

QUERY = """
query statement($slug: String!) {
  question(titleSlug: $slug) { content }
}
"""

def to_text(content: str) -> str:
    text = re.sub(r"<sup>(.*?)</sup>", r"^\1", content)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\xa0", " ")
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()

if __name__ == "__main__":
    slugs = json.loads(HELDOUT.read_text(encoding="utf-8"))
    statements = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    todo = [slug for slug in slugs if slug not in statements]
    print(f"{len(todo)} statements to fetch")

    for i, slug in enumerate(todo, start=1):
        content = gql(QUERY, {"slug": slug})["question"]["content"]
        if not content:
            print(f"[{i}/{len(todo)}] EMPTY  {slug}")
            continue
        statements[slug] = to_text(content)
        OUT.write_text(json.dumps(statements, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{i}/{len(todo)}] ok     {slug}")

    print(f"\n{len(statements)} statements saved")
    if statements:
        print("\nExample:\n" + next(iter(statements.values())))