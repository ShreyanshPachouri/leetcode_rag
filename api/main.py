import sys
from typing import Annotated, Literal

from fastapi import FastAPI, Query

sys.path.append("search")

from browse import browse
from search import search

app = FastAPI()

@app.get("/solutions")
def solutions(
    difficulty: Literal["Easy", "Medium", "Hard"] | None = None,
    tag: str | None = None,
    min_failed: Annotated[int, Query(ge=0)] = 0,
    text: Annotated[str, Query(max_length=300)] = "",
) -> list[dict]:
    if not text.strip():
        return browse(difficulty, tag, min_failed)
    filters = {"difficulty": difficulty, "tag": tag, "min_failed": min_failed}
    return search(text, text, limit=20, filters=filters)