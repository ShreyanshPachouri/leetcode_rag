import os

import httpx
from dotenv import load_dotenv
import random
import time

from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

load_dotenv()

GRAPHQL_URL = "https://leetcode.com/graphql"

SESSION = os.environ["LEETCODE_SESSION"]
CSRF = os.environ["LEETCODE_CSRF"]
USERNAME = os.environ["LEETCODE_USERNAME"]

HEADERS = {
    "Content-Type": "application/json",
    "Referer": "https://leetcode.com",
    "x-csrftoken": CSRF,
    "Cookie": f"LEETCODE_SESSION={SESSION}; csrftoken={CSRF}",
    "User-Agent": "Mozilla/5.0 (personal-dsa-memory; own-data export)",
}

MIN_DELAY = 0.5  # seconds to wait before every request

def _should_retry(exc: BaseException) -> bool:
    if isinstance(exc, httpx.TransportError):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        code = exc.response.status_code
        return code == 429 or code >= 500
    return False

@retry(
    retry=retry_if_exception(_should_retry),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=2, max=60),
    reraise=True,
)

def gql(query: str, variables: dict | None = None) -> dict:
    time.sleep(MIN_DELAY + random.uniform(0, 0.5))

    resp = httpx.post(
        GRAPHQL_URL,
        json={"query": query, "variables": variables or {}},
        headers=HEADERS,
        timeout=20,
    )
    resp.raise_for_status()
    body = resp.json()
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]