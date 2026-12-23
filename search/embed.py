import os
from math import hypot, sumprod

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-embedding-001"
DIMENSIONS = 768

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(timeout=30_000),
)

def embed(texts: list[str], task: str) -> list[list[float]]:
    response = client.models.embed_content(
        model=MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task, output_dimensionality=DIMENSIONS),
    )
    return [e.values for e in response.embeddings]


def distance(a: list[float], b: list[float]) -> float:
    return 1 - sumprod(a, b) / (hypot(*a) * hypot(*b))


if __name__ == "__main__":
    docs = embed(
        [
            "sliding window: grow the right end, shrink the left end when the window is invalid",
            "graph bfs: visit nodes level by level from the source using a queue",
        ],
        "RETRIEVAL_DOCUMENT",
    )
    query = embed(
        ["Find the length of the longest substring without repeating characters."],
        "RETRIEVAL_QUERY",
    )[0]
    print("numbers per vector:", len(query))
    print("sliding window:", round(distance(query, docs[0]), 3))
    print("graph bfs:     ", round(distance(query, docs[1]), 3))