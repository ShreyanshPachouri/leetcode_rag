import sys
from typing import Literal

sys.path.append("search")

from browse import browse
from graphs import graph_stats
from plan import submit_plan
from search import search
from unsolved import unsolved
from weak import avoided_topics, struggled_topics
from by_number import by_number, by_title

def get_weak_topics() -> dict:
    """Get the user's weakest LeetCode topics, from their real history.

    'struggled' lists topics where they fail more than usual. extra_failed is the
    extra failed attempts per problem, compared with their average for that difficulty.
    'avoided' lists topics where they solved the smallest share of the available problems.
    'on_both' names the topics that appear in both lists.
    """
    struggled = struggled_topics()
    avoided = avoided_topics()
    avoided_tags = [row["tag"] for row in avoided]
    on_both = [row["tag"] for row in struggled if row["tag"] in avoided_tags]
    return {"on_both": on_both, "struggled": struggled, "avoided": avoided}

def get_topic_stats(tag: str) -> dict:
    """Get the user's totals for one topic, whether or not it is a weak one.
    extra_failed is the extra failed attempts per problem, compared with their average for
    that difficulty. Above 0 means they fail more than usual, and below 0 means they fail
    less, so the lower number is the better one. Between -0.1 and 0.1 is about average.

    Args:
        tag: the exact LeetCode topic, such as "Two Pointers". For graphs in general, use
            "Graphs", which also counts BFS, DFS and Union-Find problems that are not on
            trees. Only this tool accepts "Graphs". Other tools need "Graph Theory".
    """
    if tag == "Graphs":
        return graph_stats()
    
    struggled = {row["tag"]: row for row in struggled_topics(min_solved=1, limit=1000)}
    avoided = {row["tag"]: row for row in avoided_topics(min_available=1, limit=1000)}
    if tag not in avoided:
        raise ValueError(f"there is no topic called {tag}")
    return {**avoided[tag], **struggled.get(tag, {})}

def rank_topics(by: Literal["hard_solved", "solved", "percent"]) -> dict:
    """Rank all LeetCode topics by what the user has solved, and get the 10 highest.
    Use this for questions about the most or the best, such as "which topic have I solved the most in".
    Topics with fewer than 20 available problems are left out.

    Args:
        by: "hard_solved" for the number of Hard problems solved, "solved" for all problems
            solved, or "percent" for the share of the available problems solved.
    """
    topics = avoided_topics(limit=1000)
    return {"highest": sorted(topics, key=lambda row: row[by], reverse=True)[:10]}

def to_solved(row: dict) -> dict:
    return {
        "frontend_id": row["frontend_id"],
        "title": row["title"],
        "difficulty": row["difficulty"],
        "failed_attempts": row["failed_attempts"],
        "total_attempts": row["total_attempts"],
        "techniques": row["summary"]["techniques"],
    }

def search_my_solutions(text: str = "", difficulty: str | None = None, tag: str | None = None) -> dict:
    """Search the problems the user has already solved, to see what they know. 
    Returns at most 8 problems, so never count them. Use get_topic_stats for totals.
    To look up one problem by its number or title, use get_solved_problem.
    total_attempts counts every submission on the problem, failed and accepted.
    failed_attempts counts only the failed ones.
    
    Args:
        text: a technique or idea in a few words, such as "shortest path with weights".
            Leave out to get the problems they failed the most.
        difficulty: "Easy", "Medium" or "Hard". Leave out for all three.
        tag: only return problems with this exact LeetCode topic, such as "Dynamic Programming".
    """
    if text.strip():
        filters = {"difficulty": difficulty, "tag": tag, "min_failed": 0}
        rows = search(text, text, limit=8, filters=filters)
    else:
        rows = browse(difficulty, tag, limit=8)
    
    return {"solved": [to_solved(row) for row in rows]}

def get_solved_problem(problem: str) -> dict:
    """Get one problem the user has solved, by its LeetCode number or its full title.
    total_attempts counts every submission on the problem, failed and accepted.
    failed_attempts counts only the failed ones.

    Args:
        problem: the number, such as "42", or the full title, such as "Trapping Rain Water".
    """
    text = str(problem).strip()
    rows = by_number([text]) or by_title(text)
    if not rows:
        raise ValueError(f"{text} is not in the user's saved solutions. Check the full title, or try search_my_solutions")
    return to_solved(rows[0])

def get_unsolved_problems(tag: str, difficulty: str | None = None) -> dict:
    """Get up to 15 problems the user has NOT solved in one topic, easiest first.

    Args:
        tag: the exact LeetCode topic, such as "Dynamic Programming".
        difficulty: "Easy", "Medium" or "Hard". Leave out for all three.
    """
    return {"unsolved": unsolved(tag, difficulty)}

TOOLS = {tool.__name__: tool for tool in [get_weak_topics, get_topic_stats, search_my_solutions, get_solved_problem, get_unsolved_problems, submit_plan, rank_topics]}

if __name__ == "__main__":
    print(get_weak_topics()["struggled"][0])
    print(search_my_solutions("knapsack", tag="Dynamic Programming")["solved"][0])
    print(get_unsolved_problems("Dynamic Programming", "Medium")["unsolved"][0])