import time

from google.genai import errors

from embed import embed
from pg import connect

BATCH = 50
DELAY = 35  # seconds between batches, about 85 texts per minute


def to_text(summary: dict) -> str:
    return "\n".join(
        [
            "Techniques: " + ", ".join(summary["techniques"]),
            "Key insight: " + summary["key_insight"],
            "Signals: " + "; ".join(summary["signals"]),
        ]
    )


if __name__ == "__main__":
    with connect() as conn:
        todo = conn.execute(
            "SELECT slug, summary FROM solutions WHERE embedding IS NULL ORDER BY slug"
        ).fetchall()
        conn.commit()
        print(f"{len(todo)} solutions to embed")
        if todo:
            print("\nExample:\n" + to_text(todo[0][1]) + "\n")

        for start in range(0, len(todo), BATCH):
            batch = todo[start : start + BATCH]
            try:
                vectors = embed([to_text(summary) for _, summary in batch], "RETRIEVAL_DOCUMENT")
            except errors.APIError as e:
                print(f"Stopped: {e.code} {str(e)[:200]}\nProgress is saved, rerun later.")
                break
            for (slug, _), vector in zip(batch, vectors, strict=True):
                conn.execute(
                    "UPDATE solutions SET embedding = %s::vector WHERE slug = %s", (vector, slug)
                )
            conn.commit()
            print(f"{start + len(batch)}/{len(todo)} done")
            if start + BATCH < len(todo):
                time.sleep(DELAY)

        done = conn.execute("SELECT COUNT(embedding) FROM solutions").fetchone()[0]
        print(f"\n{done} solutions embedded in total")