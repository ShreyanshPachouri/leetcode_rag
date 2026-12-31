import json
import time

from judge import ANSWERS, MARKS, judge
SECONDS_PER_CALL = 12  # the full Flash models allow 5 calls a minute

if __name__ == "__main__":
    answers = {row["id"]: row for row in json.loads(ANSWERS.read_text(encoding="utf-8"))}
    marks = json.loads(MARKS.read_text(encoding="utf-8"))

    agreed = caught = false_alarms = 0
    for answer_id in sorted({mark["id"] for mark in marks}):
        mine = [mark for mark in marks if mark["id"] == answer_id]
        verdicts = judge(answers[answer_id]["steps"], [mark["claim"] for mark in mine])

        for mark, verdict in zip(mine, verdicts):
            if mark["supported"] == verdict.supported:
                agreed += 1
                caught += not mark["supported"]
            else:
                false_alarms += mark["supported"]
                print(f"\n[{answer_id}] {mark['claim']}")
                print(f"    me: {mark['supported']}, judge: {verdict.supported}")
                print(f"    evidence: {verdict.evidence}")
                print(f"    problem: {verdict.problem}")
        time.sleep(SECONDS_PER_CALL)

    supported = sum(mark["supported"] for mark in marks)
    print(f"\nagreed on {agreed}/{len(marks)}")
    print(f"caught {caught}/{len(marks) - supported} unsupported claims")
    print(f"wrongly flagged {false_alarms}/{supported} supported claims")