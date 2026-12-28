from pydantic import BaseModel, Field
from hints_prompt import build_hints_prompt
from llm import BadAnswer, generate_json

class Hints(BaseModel):
    solution: str = Field(min_length=1)  # never shown, makes the LLM solve it first
    nudge: str = Field(min_length=1)
    past_problem: int | None  # one of the matches, or null if none fits
    past_work: str = Field(min_length=1)
    key_idea: str = Field(min_length=1)
    plan: list[str] = Field(min_length=1)

def write_hints(statement: str, matches: list[dict], attempts: int = 2) -> Hints:
    prompt = build_hints_prompt(statement, matches)
    allowed = [None] + [int(match["frontend_id"]) for match in matches]
    for attempt in range(1, attempts + 1):
        try:
            hints = Hints.model_validate(generate_json(prompt))
            if hints.past_problem not in allowed:
                raise ValueError(f"not one of the matches: {hints.past_problem}")
            return hints
        except ValueError as error:
            if attempt == attempts:
                raise BadAnswer(str(error)) from error

if __name__ == "__main__":
    good = {
        "solution": "Each first digit covers (n-1)! permutations, so divide to pick each digit.",
        "nudge": "Do you need to build the earlier permutations to reach the k-th?",
        "past_problem": 3577,
        "past_work": "In Computer Unlocking Permutations, you counted without listing.",
        "key_idea": "Each first digit covers a block of (n-1)! permutations.",
        "plan": ["Divide k by the block size.", "Pick that digit and remove it.", "Repeat with the remainder."],
    }
    print("ok:", Hints.model_validate(good).past_problem)
    print("ok:", Hints.model_validate({**good, "past_problem": None}).past_problem)

    bad = {**good, "nudge": ""}
    del bad["past_problem"]
    try:
        Hints.model_validate(bad)
    except ValueError as e:
        print("\nbad hints rejected:\n", e)