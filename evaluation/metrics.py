import json
import sqlite3
from pathlib import Path

K = 5
# these describe the input, not the technique
GENERIC = {"Array", "String", "Matrix"}

def technique_tags(tags: list[str]) -> set[str]:
    return set(tags) - GENERIC

def score(wanted: set[str], results: list[set[str]]) -> dict[str, float]:
    good = [bool(wanted & tags) for tags in results[:K]]
    return {
        "hit": float(any(good)),
        "precision": sum(good) / K,
        "mrr": 1 / (good.index(True) + 1) if any(good) else 0.0,
    }

if __name__ == "__main__":
    # two of five are good, first one at position 2
    print(score({"Graph"}, [{"Sorting"}, {"Graph"}, {"Greedy"}, {"Graph", "Heap"}, set()]))

    conn = sqlite3.connect("data/leetcode.db")
    all_tags = {
        slug: technique_tags(json.loads(tags))
        for slug, tags in conn.execute(
            "SELECT p.slug, p.tags FROM problems p JOIN summaries m ON m.slug = p.slug"
        )
    }
    heldout = json.loads(Path("evaluation/heldout.json").read_text(encoding="utf-8"))
    usable = [slug for slug in heldout if all_tags[slug]]
    print(f"\n{len(usable)} of {len(heldout)} have a technique tag")

    hit = precision = 0.0
    for slug in usable:
        others = [tags for other, tags in all_tags.items() if other != slug]
        share = sum(bool(all_tags[slug] & tags) for tags in others) / len(others)
        precision += share
        hit += 1 - (1 - share) ** K
    print("Picking 5 at random would score:")
    print(f"  hit       {hit / len(usable):.2f}")
    print(f"  precision {precision / len(usable):.2f}")