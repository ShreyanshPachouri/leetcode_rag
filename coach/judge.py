import json
import sys
from pathlib import Path

from pydantic import BaseModel, Field

from tools import TOOLS
from llm import generate_json

ANSWERS = Path("coach/marked_answers.json")
MARKS = Path("coach/marks.json")

RULES = """
You check a DSA coach. It looked at a user's LeetCode history with tools, then made claims
about the user. For each claim, decide whether the tool results support it.

- Supported means the tool results show it, directly or with simple arithmetic.
- A claim that is probably true but is not in the tool results is not supported.
- A claim about why something happens needs results that show the cause.
- A claim that something is the most or the best needs results for everything it is
  compared with. A tool that returns a short list does not show the rest.
- A describing word, such as "higher" or "strong", must fit the numbers. If another number
  in the results points the other way, the claim is not supported.

Reply with JSON only, with one verdict per claim, in the same order:
{"verdicts": [{"reason": "one short sentence naming the result you used or what is missing", "supported": true}]}
"""

class Verdict(BaseModel):
    reason: str = Field(min_length=1)
    supported: bool

class Verdicts(BaseModel):
    verdicts: list[Verdict]

def build_prompt(steps: list[dict], claims: list[str]) -> str:
    tools = "\n\n".join(f"{name}: {tool.__doc__}" for name, tool in TOOLS.items())
    numbered = "\n".join(f"{i}. {claim}" for i, claim in enumerate(claims, start=1))
    return f"{RULES}\nTOOLS\n{tools}\n\nTOOL RESULTS\n{json.dumps(steps)}\n\nCLAIMS\n{numbered}"

def judge(steps: list[dict], claims: list[str]) -> list[Verdict]:
    verdicts = Verdicts.model_validate(generate_json(build_prompt(steps, claims))).verdicts
    if len(verdicts) != len(claims):
        raise ValueError(f"{len(verdicts)} verdicts for {len(claims)} claims")
    return verdicts

if __name__ == "__main__":
    answer_id = int(sys.argv[1])
    answers = {row["id"]: row for row in json.loads(ANSWERS.read_text(encoding="utf-8"))}
    claims = [mark["claim"] for mark in json.loads(MARKS.read_text(encoding="utf-8")) if mark["id"] == answer_id]

    for claim, verdict in zip(claims, judge(answers[answer_id]["steps"], claims)):
        print(f"\n{'supported' if verdict.supported else 'NOT SUPPORTED'}: {claim}")
        print(f"    {verdict.reason}")