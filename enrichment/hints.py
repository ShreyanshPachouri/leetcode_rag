from pydantic import BaseModel, Field

class Hints(BaseModel):
    solution: str = Field(min_length=1)  # never shown, makes the LLM solve it first
    nudge: str = Field(min_length=1)
    past_problem: int | None  # one of the matches, or null if none fits
    past_work: str = Field(min_length=1)
    key_idea: str = Field(min_length=1)
    plan: str = Field(min_length=1)

if __name__ == "__main__":
    good = {
        "solution": "Each first digit covers (n-1)! permutations, so divide to pick each digit.",
        "nudge": "Do you need to build the earlier permutations to reach the k-th?",
        "past_problem": 3577,
        "past_work": "In Computer Unlocking Permutations, you counted without listing.",
        "key_idea": "Each first digit covers a block of (n-1)! permutations.",
        "plan": "Divide k by the block size, pick the digit, remove it, repeat.",
    }
    print("ok:", Hints.model_validate(good).past_problem)
    print("ok:", Hints.model_validate({**good, "past_problem": None}).past_problem)

    bad = {**good, "nudge": ""}
    del bad["past_problem"]
    try:
        Hints.model_validate(bad)
    except ValueError as e:
        print("\nbad hints rejected:\n", e)