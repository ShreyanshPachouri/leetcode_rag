from collections import Counter
from datetime import date

from fastapi import HTTPException, Request

DAILY_LIMIT = 30

used = Counter()  # (day, visitor) → AI requests so far

def check_limit(request: Request) -> None:
    today = date.today()
    visitor = (today, request.client.host)
    if used[visitor] >= DAILY_LIMIT:
        raise HTTPException(429, "You have reached today's limit. Please come back tomorrow.")
    used[visitor] += 1