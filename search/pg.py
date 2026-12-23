import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

def connect() -> psycopg.Connection:
    return psycopg.connect(os.environ["DATABASE_URL"])


if __name__ == "__main__":
    with connect() as conn:
        row = conn.execute(
            "SELECT '[1, 0]'::vector <=> '[1, 0]'::vector, '[1, 0]'::vector <=> '[0, 1]'::vector"
        ).fetchone()
        print("same direction:", row[0])
        print("unrelated:", row[1])