import sys

from psycopg.rows import dict_row
from pydantic import BaseModel, Field

sys.path.append("search")

from pg import connect

class Pick(BaseModel):
    number: int
    reason: str = Field(min_length=1)

class Plan(BaseModel):
    topic: str = Field(min_length=1)
    problems: list[Pick] = Field(min_length=1, max_length=10)

LOOKUP = """
SELECT frontend_id::int AS number, title, slug, difficulty, tags, solved, premium
FROM catalogue
WHERE frontend_id = ANY(%(numbers)s)
"""

def find_mistakes(plan: Plan, found: dict[int, dict]) -> list[str]:
    mistakes = []
    numbers = [pick.number for pick in plan.problems]
    if len(set(numbers)) < len(numbers):
        mistakes.append("the same problem appears twice")
    for number in numbers:
        problem = found.get(number)
        if problem is None:
            mistakes.append(f"{number} does not exist")
        elif problem["solved"]:
            mistakes.append(f"{number} is already solved")
        elif problem["premium"]:
            mistakes.append(f"{number} is a Premium problem")
        elif plan.topic not in problem["tags"]:
            mistakes.append(f"{number} is not tagged {plan.topic}")
    return mistakes

def submit_plan(topic: str, problems: list[Pick]) -> dict:
    """Submit the finished practice plan. This is how you give the user a plan.

    Args:
        topic: the exact LeetCode topic the plan is for, such as "Dynamic Programming".
        problems: the problems in the order to solve them. Each has the problem's number
            and a reason, which is one line on why this user should solve it.
    """
    plan = Plan.model_validate({"topic": topic, "problems": problems})
    with connect() as conn:
        rows = conn.cursor(row_factory=dict_row).execute(
            LOOKUP, {"numbers": [str(pick.number) for pick in plan.problems]}
        ).fetchall()
    found = {row["number"]: row for row in rows}

    mistakes = find_mistakes(plan, found)
    if mistakes:
        raise ValueError("; ".join(mistakes))

    return {"topic": plan.topic, "problems": [
        {
            "number": pick.number,
            "title": found[pick.number]["title"],
            "slug": found[pick.number]["slug"],
            "difficulty": found[pick.number]["difficulty"],
            "reason": pick.reason,
        }
        for pick in plan.problems
    ]}

if __name__ == "__main__":
    def try_plan(*numbers: int) -> None:
        try:
            plan = submit_plan("Dynamic Programming", [{"number": n, "reason": "test"} for n in numbers])
            print("ok:", [problem["title"] for problem in plan["problems"]])
        except ValueError as error:
            print("rejected:", error)

    try_plan(119, 91)
    try_plan(416, 526, 999999, 91, 91)