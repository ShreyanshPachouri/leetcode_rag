import sys
from typing import Annotated, Literal

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field  

sys.path.append("search")

from browse import browse
from search import find_similar, search

app = FastAPI()

class Problem(BaseModel):
    model_config = {"str_strip_whitespace": True}

    statement: str = Field(min_length=100, max_length=10_000)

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

@app.post("/similar")
def similar(problem: Problem) -> dict:
    guessed, matches = find_similar(problem.statement)
    return {"guess": guessed, "matches": matches}