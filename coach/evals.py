import json
import re
import sys
import time
from pathlib import Path

from agent import run
from graphs import graph_stats
from tools import get_weak_topics
from pg import connect
from weak import avoided_topics

OUT = Path("data/coach_runs.json")
SECONDS_PER_CALL = 5  # the free tier allows 15 calls a minute

def solved_count(tag: str) -> int:
    with connect() as conn:
        return conn.execute("SELECT count(*) FROM solutions WHERE %s = ANY(tags)", [tag]).fetchone()[0]

def total_attempts(number: int) -> int:
    with connect() as conn:
        return conn.execute("SELECT total_attempts FROM solutions WHERE frontend_id = %s", [str(number)]).fetchone()[0]

def weakest_topics() -> list[str]:
    weak = get_weak_topics()
    if weak["on_both"]:
        return weak["on_both"][:1]
    return [row["tag"] for row in weak["struggled"] + weak["avoided"]]

def check_plan(answer, topics: list[str], count: int, difficulty: str | None = None) -> list[str]:
    if not isinstance(answer, dict):
        return ["no plan submitted"]
    mistakes = []
    if answer["topic"] not in topics:
        mistakes.append(f"topic is {answer['topic']}, expected {' or '.join(topics)}")
    if len(answer["problems"]) != count:
        mistakes.append(f"{len(answer['problems'])} problems, expected {count}")
    if difficulty and any(problem["difficulty"] != difficulty for problem in answer["problems"]):
        mistakes.append(f"not all {difficulty}")
    return mistakes

def check_count(answer, expected: int) -> list[str]:
    if not isinstance(answer, str):
        return ["no text answer"]
    if not re.search(rf"\b{expected}\b", answer):
        return [f"never says {expected}"]
    return []

def check_most_hards(answer) -> list[str]:
    if not isinstance(answer, str):
        return ["no text answer"]
    top = max(avoided_topics(limit=1000), key=lambda row: row["hard_solved"])
    if top["tag"] not in answer:
        return [f"never says {top['tag']}"]
    return check_count(answer, top["hard_solved"])

def check_graphs_or_trees(answer) -> list[str]:
    return check_count(answer, graph_stats()["solved"]) + check_count(answer, solved_count("Tree"))

CASES = [
    ("Find my weakest pattern and give me a 5-problem plan.",
     lambda answer: check_plan(answer, weakest_topics(), 5)),
    ("Give me 3 Medium Trie problems to practise.",
     lambda answer: check_plan(answer, ["Trie"], 3, "Medium")),
    ("How many Binary Search problems have I solved?",
     lambda answer: check_count(answer, solved_count("Binary Search"))),
    ("How many Two Pointers problems have I solved?",
     lambda answer: check_count(answer, solved_count("Two Pointers"))),
    ("How many total submissions do I have on problem 3?",
    lambda answer: check_count(answer, total_attempts(3))),
    ("Which topic have I solved the most Hard problems in?", check_most_hards),
    ("What should I focus on more between graphs and trees?", check_graphs_or_trees),
]

if __name__ == "__main__":
    times = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    records = []
    for question, check in CASES:
        for _ in range(times):
            print(f"\n{question}")
            record = run(question)
            mistakes = check(record["answer"])
            print("PASS" if not mistakes else f"FAIL: {'; '.join(mistakes)}")
            records.append({"question": question, "mistakes": mistakes, **record})
            OUT.write_text(json.dumps(records, indent=2), encoding="utf-8")
            time.sleep(SECONDS_PER_CALL * record["llm_calls"])

    passed = sum(not record["mistakes"] for record in records)
    calls = sum(record["llm_calls"] for record in records)
    print(f"\n{passed}/{len(records)} passed, {calls} LLM calls")