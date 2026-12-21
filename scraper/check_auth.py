"""Smoke test: is my session valid, and how many problems have I solved?"""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables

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

QUERY = """
query check($username: String!) {
  userStatus { username isSignedIn }
  matchedUser(username: $username) {
    submitStatsGlobal { acSubmissionNum { difficulty count } }
  }
}
"""

resp = httpx.post(
    "https://leetcode.com/graphql",
    json={"query": QUERY, "variables": {"username": USERNAME}},
    headers=HEADERS,
    timeout=20,
)
print("HTTP", resp.status_code)
data = resp.json()["data"]

status = data["userStatus"]
print("Signed in:", status["isSignedIn"], "as", status["username"])
for row in data["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]:
    print(f"  {row['difficulty']:<6} {row['count']}")
