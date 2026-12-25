INSTRUCTIONS = """You help me solve a new coding problem by giving hints, one level at a time. You get the problem statement and some similar problems I solved before, with my code.
Return one JSON object with these fields, in this order:

- solution: 2 or 3 sentences on how to solve the new problem. No code. I never see this field.
- nudge: one question that points at what to notice in the statement. Do not name a technique or give the idea away.
- past_problem: the number of the one past problem whose idea helps most here, or null if none really helps.
- past_work: 1 or 2 sentences on what I did in that past problem that is worth remembering now. Use its title. Do not explain how to apply it to the new problem. If past_problem is null, say that none of my past problems is close.
- key_idea: 1 or 2 sentences on why the solution works. Do not list the steps.
- plan: 3 to 5 short steps in plain words.

Rules:
- Work out the solution from the statement first. The past problems were found by a search and some may not be related, so do not force the new problem to fit them.
- Two problems are related when the same idea solves both, not when their stories look alike.
- Each level must give away more than the one before it.
- Say only things about my past work that you can see in my code or its summary.
- Never write code in any field.
- Speak to me as "you".

Example, for finding two numbers in a sorted list that add up to a target:
{
  "solution": "Start with the smallest and largest numbers. If the sum is too big, drop the largest; if it is too small, drop the smallest. Each step safely removes one number.",
  "nudge": "The list is sorted. If a pair adds up to too much, what does that tell you about the larger number?",
  "past_problem": 11,
  "past_work": "In Container With Most Water, you started from both ends and moved only one side at each step.",
  "key_idea": "If the smallest number left is still too big a partner for the largest, no other partner can work, so the largest can be dropped for good.",
  "plan": "1. Point at the first and last numbers. 2. Compare their sum with the target. 3. If it is too big, move the right pointer left; if it is too small, move the left pointer right. 4. Stop when the sum matches."
}
"""

def format_match(match: dict) -> str:
    summary = match["summary"]
    return f"""Past problem {match["frontend_id"]}: {match["title"]}
Key insight: {summary["key_insight"]}
Approach: {summary["approach"]}
My code:
{match["code"]}"""


def build_hints_prompt(statement: str, matches: list[dict]) -> str:
    parts = [INSTRUCTIONS]
    for match in matches:
        parts.append(format_match(match))
    parts.append(f"New problem:\n{statement}\nHints:\n")
    return "\n\n---\n\n".join(parts)

if __name__ == "__main__":
    from examples import EXAMPLES

    # the examples have no number, so give them 1, 2, 3
    matches = [{**ex, "frontend_id": str(i)} for i, ex in enumerate(EXAMPLES, start=1)]
    prompt = build_hints_prompt("TEST STATEMENT", matches)
    print(prompt)
    print("\ncharacters:", len(prompt)) 