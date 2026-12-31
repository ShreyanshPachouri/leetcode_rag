import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
TIMEOUT_SECONDS = int(os.environ.get("GEMINI_TIMEOUT", "30"))

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(
        timeout= TIMEOUT_SECONDS * 1000,  # milliseconds,  # milliseconds
        retry_options=types.HttpRetryOptions(attempts=3, initial_delay=2, max_delay=60),
    ),
)

class BadAnswer(ValueError):
    """The LLM kept giving answers in the wrong shape."""

def generate_json(prompt: str) -> dict:
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)