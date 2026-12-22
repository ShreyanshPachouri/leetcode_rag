import json

from examples import EXAMPLES
from techniques import TECHNIQUES

INSTRUCTIONS = f"""You summarise accepted LeetCode solutions written in Java.
You get a problem title and the code. Return one JSON object with these fields:

- techniques: 1 to 3 names, main one first, chosen only from the allowed list. Include only techniques the solution depends on, not minor steps. One name is often enough.
- key_insight: 1 or 2 sentences on why the solution works, not what the code does.
- signals: 2 or 3 short clues a reader would find in the problem statement: what is given, what is asked, what the limits are. They must stay true whichever way it is solved.
- approach: 2 or 3 sentences on what this code does, including its key conditions.
- time: big-O only, such as O(n log n). Count every part, including library calls such as sorting.
- space: big-O only, extra space used.

Rules:
- Describe this code only. If you know a better or more common solution, do not mention it.
- Ignore commented-out code and methods that are never called.
- Do not use the problem's story words, such as "lonely" or "bananas", in key_insight or signals.
- Do not mention the code, helper functions, data structures or techniques in signals.
- Use "linear scan" only when a simple pass over the data is the whole idea, not for every loop.
- Use "other" only if nothing in the allowed list fits.
- Never write about subproblems, recursion or optimisation in signals. A problem statement would not mention them.
- Use "grid dp" only for dynamic programming that moves between cells of an input grid. A grid without a DP table is not "grid dp". For DP on two strings, use "subsequence dp".
- If the code handles an exception or an extra allowed move, such as skipping or removing one element, say so in key_insight and signals.

Allowed techniques:
{", ".join(TECHNIQUES)}
"""

def format_problem(title: str, code: str) -> str:
    return f"Title: {title}\nCode:\n{code}\nSummary:\n"


def build_prompt(title: str, code: str) -> str:
    parts = [INSTRUCTIONS]
    for ex in EXAMPLES:
        answer = json.dumps(ex["summary"], indent=2)
        parts.append(format_problem(ex["title"], ex["code"]) + answer)
    parts.append(format_problem(title, code))
    return "\n\n---\n\n".join(parts)


if __name__ == "__main__":
    for ex in EXAMPLES:
        for t in ex["summary"]["techniques"]:
            assert t in TECHNIQUES, f"not in list: {t}"

    prompt = build_prompt("Test Problem", "class Solution { }")
    print(prompt)
    print("\ncharacters:", len(prompt))