from psycopg.rows import dict_row

from pg import connect

IS_GRAPH = """(
    'Graph Theory' = ANY(tags)
    OR (
        tags && ARRAY['Breadth-First Search', 'Depth-First Search', 'Union-Find',
                      'Topological Sort', 'Shortest Path']
        AND NOT tags && ARRAY['Tree', 'Knapsack Problem']
    )
)"""

GRAPHS = f"""
SELECT frontend_id, title, difficulty, tags, solved
FROM catalogue
WHERE NOT premium AND {IS_GRAPH}
ORDER BY frontend_id::int
"""

def graph_problems() -> list[dict]:
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(GRAPHS).fetchall()

GRAPH_STATS = f"""
WITH usual AS (
    SELECT difficulty, avg(failed_attempts) AS failed
    FROM solutions
    GROUP BY difficulty
),
extra AS (
    SELECT round(avg(failed_attempts - failed), 2)::float AS extra_failed
    FROM solutions
    JOIN usual USING (difficulty)
    WHERE {IS_GRAPH}
)
SELECT 'Graphs' AS tag,
       count(*) FILTER (WHERE solved) AS solved,
       count(*) AS available,
       round(100.0 * count(*) FILTER (WHERE solved) / count(*))::int AS percent,
       count(*) FILTER (WHERE solved AND difficulty = 'Hard') AS hard_solved,
       count(*) FILTER (WHERE difficulty = 'Hard') AS hard_available,
       (SELECT extra_failed FROM extra) AS extra_failed
FROM catalogue
WHERE NOT premium AND {IS_GRAPH}
"""

def graph_stats() -> dict:
    with connect() as conn:
        return conn.cursor(row_factory=dict_row).execute(GRAPH_STATS).fetchone()

if __name__ == "__main__":
    print(graph_stats())
    rows = graph_problems()
    solved = [row for row in rows if row["solved"]]
    added = [row for row in solved if "Graph Theory" not in row["tags"]]

    print(f"{len(solved)} solved out of {len(rows)}")
    print(f"{len(added)} of the solved ones have no Graph Theory tag:")
    for row in added:
        print(f"  {row['frontend_id']}. {row['title']} {row['tags']}")