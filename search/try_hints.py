import json
import sys
from pathlib import Path

from search import find_similar
from hints import write_hints

statements = json.loads(Path("data/statements.json").read_text(encoding="utf-8"))

for name in sys.argv[1:]:
    # a test problem's slug, or a path to a text file
    statement = statements.get(name) or Path(name).read_text(encoding="utf-8")
    _, matches = find_similar(statement, hide=name)
    hints = write_hints(statement, matches)

    print(f"\n=== {name}")
    print("Matches:", ", ".join(f"{m['frontend_id']}. {m['title']}" for m in matches))
    for field, value in hints.model_dump().items():
        print(f"\n{field}: {value}")