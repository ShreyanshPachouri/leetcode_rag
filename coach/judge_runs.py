import json
import sys
import time

from claims import split_claims
from evals import OUT
from judge import judge
from score_judge import SECONDS_PER_CALL

if __name__ == "__main__":
    words = sys.argv[1].lower()
    runs = json.loads(OUT.read_text(encoding="utf-8"))
    runs = [run for run in runs if words in run["question"].lower() and isinstance(run["answer"], str)]

    total = supported = 0
    for run in runs:
        print(f"\n{run['question']}")
        claims = split_claims(run["answer"])
        if not claims:
            print("  no claims")
            continue

        for claim, verdict in zip(claims, judge(run["steps"], claims)):
            total += 1
            supported += verdict.supported
            print(f"  {'ok ' if verdict.supported else 'BAD'} {claim}")
            if not verdict.supported:
                print(f"        {verdict.problem}")
        time.sleep(SECONDS_PER_CALL)

    print(f"\n{supported}/{total} claims supported in {len(runs)} answers")