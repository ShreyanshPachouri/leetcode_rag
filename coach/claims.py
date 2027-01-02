import json
import sys

from pydantic import BaseModel

from judge import ANSWERS, MARKS
from llm import FLASH_LITE, BadAnswer, generate_json

RULES = """
You split a DSA coach's answer into the claims it makes about the user, so that each one
can be checked separately.

- Include every claim about the user: their numbers, their strengths and weaknesses, how
  their topics compare, and why something happens to them.
- Leave out advice such as "you should focus on X", questions, offers, and general facts
  that are not about the user.
- A general sentence can hide a claim about the user. If part of it says how a topic affects
  the user's results, include that part, even if it never says "you".
- One claim is one thing to check. A count, its total and its percentage are one claim. An
  opinion drawn from a number is a separate claim from the number.
- Keep the coach's describing words, such as "slightly" or "very strong". Never make a
  claim softer, stronger or more correct than the coach did.
- Each claim is a full sentence that makes sense alone, so write the topic's name instead
  of "it" or "here".
- If the coach says the same thing twice, write it once.

Example answer: "You've solved 12 of 60 Stack problems (20%), so you clearly avoid them.
Stacks are common in interviews, so weak basics there will hurt. You should try 3 this week!"
Example reply: {"claims": ["You solved 12 of 60 Stack problems, 20%.", "You clearly avoid Stack problems.",
"Weak Stack basics will hurt you in interviews."]}

Reply with JSON only. If there are no claims about the user, reply {"claims": []}.
"""

class Claims(BaseModel):
    claims: list[str]

def split_claims(answer: str, attempts: int = 3) -> list[str]:
    prompt = f"{RULES}\nANSWER\n{answer}"
    for attempt in range(1, attempts + 1):
        try:
          return Claims.model_validate(generate_json(prompt, FLASH_LITE)).claims
        except ValueError as error:
            print(f"    attempt {attempt} failed: {type(error).__name__}")
            if attempt == attempts:
                raise BadAnswer(str(error)) from error

if __name__ == "__main__":
    answer_id = int(sys.argv[1])
    answers = {row["id"]: row for row in json.loads(ANSWERS.read_text(encoding="utf-8"))}

    print("MINE")
    for mark in json.loads(MARKS.read_text(encoding="utf-8")):
        if mark["id"] == answer_id:
            print(f"  - {mark['claim']}")

    print("\nFLASH-LITE")
    for claim in split_claims(answers[answer_id]["answer"]):
        print(f"  - {claim}")