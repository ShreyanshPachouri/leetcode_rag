import json
import sys
import time
from pathlib import Path

from agent import run
from evals import SECONDS_PER_CALL

OUT = Path("data/open_answers.json")
TIMES = 2

QUESTIONS = [
    "How many total attempts did I make on problem 2211?",
    "Why do I struggle in contests?",
    "Am I good enough in BFS? How to improve further?",
    "What should I focus on more between graphs and trees?",
    "Which topic is the one in which I have solved the most hards?",
]

if __name__ == "__main__":
    if OUT.exists():
        sys.exit(f"{OUT} already exists. Delete it first if you want new answers.")

    records = []
    for question in QUESTIONS:
        for _ in range(TIMES):
            print(f"\n{question}")
            record = run(question)
            print(record["answer"])
            records.append({"id": len(records) + 1, "question": question, **record})
            OUT.write_text(json.dumps(records, indent=2), encoding="utf-8")
            time.sleep(SECONDS_PER_CALL * record["llm_calls"])

    calls = sum(record["llm_calls"] for record in records)
    print(f"\n{len(records)} answers saved to {OUT}, {calls} LLM calls")