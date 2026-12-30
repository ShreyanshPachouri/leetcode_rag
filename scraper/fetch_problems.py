import json

from client import gql
from db import connect

QUERY = """
query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
  problemsetQuestionList: questionList(
    categorySlug: $categorySlug
    limit: $limit
    skip: $skip
    filters: $filters
  ) {
    total: totalNum
    questions: data {
      frontendQuestionId: questionFrontendId
      title
      titleSlug
      difficulty
      status
      paidOnly: isPaidOnly
      topicTags { name }
    }
  }
}
"""

PAGE_SIZE = 50

def fetch_all(filters: dict) -> list[dict]:  # changed: was fetch_all_solved()
    questions = []
    skip = 0
    while True:
        data = gql(QUERY, {
            "categorySlug": "",
            "skip": skip,
            "limit": PAGE_SIZE,
            "filters": filters,  # changed: was {"status": "AC"}
        })
        page = data["problemsetQuestionList"]
        questions.extend(page["questions"])
        print(f"fetched {len(questions)}/{page['total']}")
        skip += PAGE_SIZE
        if skip >= page["total"] or not page["questions"]:
            break
    return questions


def save(conn, questions: list[dict]) -> None:
    rows = [
        (
            q["titleSlug"],
            q["frontendQuestionId"],
            q["title"],
            q["difficulty"],
            json.dumps([t["name"] for t in q["topicTags"]]),
        )
        for q in questions
    ]
    conn.executemany(
        """
        INSERT INTO problems (slug, frontend_id, title, difficulty, tags)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(slug) DO UPDATE SET
            frontend_id = excluded.frontend_id,
            title       = excluded.title,
            difficulty  = excluded.difficulty,
            tags        = excluded.tags
        """,
        rows,
    )
    conn.commit()


if __name__ == "__main__":
    conn = connect()
    questions = fetch_all({"status": "AC"})  # changed: was fetch_all_solved()
    save(conn, questions)
    for difficulty, count in conn.execute(
        "SELECT difficulty, COUNT(*) FROM problems GROUP BY difficulty"
    ):
        print(f"{difficulty:<6} {count}")