import json
import sys
from pathlib import Path

from guess_prompt import build_guess_prompt
from summary import Guess
from llm import BadAnswer, generate_json

def guess(statement: str, attempts: int = 2) -> Guess:
    prompt = build_guess_prompt(statement)
    for attempt in range(1, attempts + 1):
        try:
            return Guess.model_validate(generate_json(prompt))
        except ValueError as error:
            if attempt == attempts:
               raise BadAnswer(str(error)) from error


if __name__ == "__main__":
    statements = json.loads(Path("data/statements.json").read_text(encoding="utf-8"))
    for name in sys.argv[1:]:
        # a test problem's slug, or a path to a text file
        text = statements.get(name) or Path(name).read_text(encoding="utf-8")
        print(f"\n=== {name}")
        print(guess(text).model_dump_json(indent=2))