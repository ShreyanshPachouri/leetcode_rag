import sys

sys.path.append("search")

from search import search
from unsolved import unsolved
from weak import avoided_topics, struggled_topics

def get_weak_topics() -> dict:
    """Get the user's weakest LeetCode topics, from their real history.

    'struggled' lists topics where they fail more than usual. extra_failed is the
    extra failed attempts per problem, compared with their average for that difficulty.
    'avoided' lists topics where they solved the smallest share of the available problems.
    """
    return {"struggled": struggled_topics(), "avoided": avoided_topics()}

def search_my_solutions(text: str, difficulty: str | None = None, tag: str | None = None) -> dict:
    """Search the problems the user has already solved, to see what they know.

    Args:
        text: a technique or idea in a few words, such as "shortest path with weights".
        difficulty: "Easy", "Medium" or "Hard". Leave out for all three.
        tag: only return problems with this exact LeetCode topic, such as "Dynamic Programming".
    """
    rows = search(text, text, limit=8, filters={"difficulty": difficulty, "tag": tag, "min_failed": 0})
    return {"solved": [
        {
            "frontend_id": row["frontend_id"],
            "title": row["title"],
            "difficulty": row["difficulty"],
            "failed_attempts": row["failed_attempts"],
            "techniques": row["summary"]["techniques"],
        }
        for row in rows
    ]}

def get_unsolved_problems(tag: str, difficulty: str | None = None) -> dict:
    """Get up to 15 problems the user has NOT solved in one topic, easiest first.

    Args:
        tag: the exact LeetCode topic, such as "Dynamic Programming".
        difficulty: "Easy", "Medium" or "Hard". Leave out for all three.
    """
    return {"unsolved": unsolved(tag, difficulty)}

TOOLS = {tool.__name__: tool for tool in [get_weak_topics, search_my_solutions, get_unsolved_problems]}

if __name__ == "__main__":
    print(get_weak_topics()["struggled"][0])
    print(search_my_solutions("knapsack", tag="Dynamic Programming")["solved"][0])
    print(get_unsolved_problems("Dynamic Programming", "Medium")["unsolved"][0])