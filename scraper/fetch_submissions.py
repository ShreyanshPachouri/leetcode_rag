from client import gql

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

if __name__ == "__main__":
    data = gql(CODE_QUERY, {"submissionId": 1385295171})
    details = data["submissionDetails"]
    print("Slug:", details["question"]["titleSlug"])
    print("Lang:", details["lang"]["name"])
    print("Code length:", len(details["code"]), "characters")
    print("---")
    print(details["code"])