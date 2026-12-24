import json

from examples import EXAMPLES
from techniques import TECHNIQUES

FIELDS = ("techniques", "key_insight", "signals")

INSTRUCTIONS = f"""You read a coding problem statement and predict how it is best solved.
Return one JSON object with these fields:

- techniques: 1 to 3 names, main one first, chosen only from the allowed list. Include only techniques the solution depends on, not minor steps. One name is often enough.
- key_insight: 1 or 2 sentences on why the solution works, not the steps it takes.
- signals: 2 or 3 short clues from the statement: what is given, what is asked, what the limits are. They must stay true whichever way it is solved.

Rules:
- Work out the solution first. The statement may hide the technique behind a story, so do not pick a technique just because a word in the statement resembles it.
- Do not use the problem's story words, such as "lonely" or "bananas", in key_insight or signals.
- Do not mention data structures, techniques, subproblems, recursion or optimisation in signals.
- Use "linear scan" only when a simple pass over the data is the whole idea.
- Use "other" only if nothing in the allowed list fits.
- Use "grid dp" only for dynamic programming that moves between cells of an input grid. For DP on two strings, use "subsequence dp".
- If the problem has an exception or an extra allowed move, such as skipping or removing one element, say so in key_insight and signals.
- If limits are given, use them to rule out solutions that are too slow. If they are not given, do not invent them.

Allowed techniques:
{", ".join(TECHNIQUES)}
"""


def format_statement(statement: str) -> str:
    return f"Statement:\n{statement}\nPrediction:\n"


def build_guess_prompt(statement: str) -> str:
    parts = [INSTRUCTIONS]
    for ex in EXAMPLES:
        answer = {field: ex["summary"][field] for field in FIELDS}
        parts.append(format_statement(ex["statement"]) + json.dumps(answer, indent=2))
    parts.append(format_statement(statement))
    return "\n\n---\n\n".join(parts)


if __name__ == "__main__":
    prompt = build_guess_prompt("TEST STATEMENT")
    print(prompt)
    print("\ncharacters:", len(prompt))