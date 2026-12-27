import sys
from typing import Annotated, Literal

from fastapi import FastAPI, Query

sys.path.append("search")

from browse import browse

app = FastAPI()

@app.get("/solutions")
def solutions(
    difficulty: Literal["Easy", "Medium", "Hard"] | None = None,
    tag: str | None = None,
    min_failed: Annotated[int, Query(ge=0)] = 0,
) -> list[dict]:
    return browse(difficulty, tag, min_failed)