import os
import sys
from typing import Annotated, Literal

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field 
from fastapi.responses import JSONResponse
from google.genai.errors import APIError
from httpx2 import TransportError     # under the APIError import

sys.path.append("search")

from api.limit import check_limit
from browse import browse
from by_number import by_number
from search import find_similar, search
from hints import write_hints
from llm import BadAnswer             # under the search import 

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ.get("FRONTEND_URL", "http://localhost:3000")],
    allow_headers=["Content-Type"],
    allow_methods=["GET", "POST"],
)

@app.exception_handler(APIError)
@app.exception_handler(BadAnswer)
@app.exception_handler(TransportError)
def gemini_failed(request: Request, error: Exception) -> JSONResponse:
    print("Gemini error:", error)
    if isinstance(error, APIError) and error.code == 429:
        message = "The free AI limit is used up for now. Please try again later."
    else:
        message = "The AI service is not responding. Please try again in a minute."
    return JSONResponse({"detail": message}, status_code=503)

class Problem(BaseModel):
    model_config = {"str_strip_whitespace": True}

    statement: str = Field(min_length=100, max_length=10_000)

class HintsRequest(Problem):
    numbers: list[str] = Field(max_length=5)

@app.get("/solutions")
def solutions(
    request: Request,
    difficulty: Literal["Easy", "Medium", "Hard"] | None = None,
    tag: str | None = None,
    min_failed: Annotated[int, Query(ge=0)] = 0,
    text: Annotated[str, Query(max_length=300)] = "",
) -> list[dict]:
    if not text.strip():
        return browse(difficulty, tag, min_failed)
    check_limit(request)
    filters = {"difficulty": difficulty, "tag": tag, "min_failed": min_failed}
    return search(text, text, limit=20, filters=filters)

@app.post("/similar")
def similar(request: Request, problem: Problem) -> dict:
    check_limit(request)
    guessed, matches = find_similar(problem.statement)
    return {"guess": guessed, "matches": matches}


@app.post("/hints")
def hints(request: Request, body: HintsRequest) -> dict:
    check_limit(request)
    matches = by_number(body.numbers)
    return write_hints(body.statement, matches).model_dump(exclude={"solution"})