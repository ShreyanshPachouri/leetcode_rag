import time
import httpx
from client import gql
from db import connect

SUBMISSIONS_QUERY = """
query submissionList($questionSlug: String!, $offset: Int!, $limit: Int!, $lastKey: String) {
  questionSubmissionList(
    questionSlug: $questionSlug
    offset: $offset
    limit: $limit
    lastKey: $lastKey
  ) {
    lastKey
    hasNext
    submissions {
      id
      statusDisplay
      lang
      timestamp
      runtime
      memory
    }
  }
}
"""

CODE_QUERY = """
query submissionDetails($submissionId: Int!) {
  submissionDetails(submissionId: $submissionId) {
    code
    lang { name }
    question { titleSlug }
  }
}
"""

MAX_CONSECUTIVE_ERRORS = 10

def fetch_submission_list(slug: str) -> list[dict]:
    submissions = []
    offset = 0
    last_key = None
    while True:
        data = gql(SUBMISSIONS_QUERY, {
            "questionSlug": slug,
            "offset": offset,
            "limit": 20,
            "lastKey": last_key,
        })
        page = data["questionSubmissionList"]
        submissions.extend(page["submissions"])
        if not page["hasNext"]:
            break
        offset += 20
        last_key = page["lastKey"]
    return submissions


def fetch_code(submission_id: int) -> str:
    data = gql(CODE_QUERY, {"submissionId": submission_id})
    return data["submissionDetails"]["code"]


# Piece 11: fetch + save ONE problem, all-or-nothing
def scrape_problem(conn, slug: str) -> int:
    subs = fetch_submission_list(slug)
    accepted = [s for s in subs if s["statusDisplay"] == "Accepted"]
    if not accepted:
        raise RuntimeError("no Accepted submission found")
    latest = max(accepted, key=lambda s: int(s["timestamp"]))
    code = fetch_code(int(latest["id"]))

    rows = [
        (
            int(s["id"]),
            slug,
            s["statusDisplay"],
            s["lang"],
            int(s["timestamp"]),
            s["runtime"],
            s["memory"],
            code if s["id"] == latest["id"] else None,
        )
        for s in subs
    ]

    with conn:  # one transaction: either everything below is saved, or nothing
        conn.execute("DELETE FROM submissions WHERE slug = ?", (slug,))
        conn.executemany(
            "INSERT INTO submissions (id, slug, status, lang, timestamp, runtime, memory, code) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            rows,
        )
        conn.execute(
            "UPDATE problems SET scrape_status = 'done', error = NULL, scraped_at = ? WHERE slug = ?",
            (int(time.time()), slug),
        )
    return len(subs)


def mark_error(conn, slug: str, exc: Exception) -> None:
    with conn:
        conn.execute(
            "UPDATE problems SET scrape_status = 'error', error = ? WHERE slug = ?",
            (f"{type(exc).__name__}: {exc}"[:500], slug),
        )


# Piece 12: loop over everything not done yet
if __name__ == "__main__":
    conn = connect()
    slugs = [
        row[0]
        for row in conn.execute(
            "SELECT slug FROM problems WHERE scrape_status != 'done' "
            "ORDER BY CAST(frontend_id AS INTEGER)"
        )
    ]
    total = len(slugs)
    print(f"{total} problems to scrape")

    start = time.time()
    consecutive_errors = 0
    for i, slug in enumerate(slugs, start=1):
        mins = (time.time() - start) / 60
        try:
            n = scrape_problem(conn, slug)
            consecutive_errors = 0
            print(f"[{i}/{total}] {mins:5.1f}m  ok     {slug} ({n} submissions)")
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (401, 403):
                print(f"Got {e.response.status_code}: your cookie probably expired. "
                      "Refresh .env and rerun - progress is saved.")
                break
            mark_error(conn, slug, e)
            consecutive_errors += 1
            print(f"[{i}/{total}] {mins:5.1f}m  ERROR  {slug}: {e}")
        except Exception as e:
            mark_error(conn, slug, e)
            consecutive_errors += 1
            print(f"[{i}/{total}] {mins:5.1f}m  ERROR  {slug}: {e}")

        if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
            print(f"{MAX_CONSECUTIVE_ERRORS} errors in a row - stopping. "
                  "Check the cookie / your connection, then rerun.")
            break

    print("\nStatus summary:")
    for status, count in conn.execute(
        "SELECT scrape_status, COUNT(*) FROM problems GROUP BY scrape_status"
    ):
        print(f"  {status:<8} {count}")
