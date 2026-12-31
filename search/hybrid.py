# an empty filter (NULL) lets every row through
FILTERS = """
    (%(difficulty)s::text IS NULL OR difficulty = %(difficulty)s)
    AND (%(tag)s::text IS NULL OR %(tag)s = ANY(tags))
    AND failed_attempts >= %(min_failed)s
"""
NO_FILTERS = {"difficulty": None, "tag": None, "min_failed": 0}

# each list gives a solution 1 / (60 + its place), so agreeing lists win
HYBRID = f"""
WITH by_meaning AS (
    SELECT slug, row_number() OVER (ORDER BY embedding <=> %(vector)s::vector) AS place
    FROM solutions
    WHERE slug != %(slug)s AND {FILTERS}
    ORDER BY place
    LIMIT 50
),
by_words AS (
    SELECT slug, row_number() OVER (
        ORDER BY words <@> to_bm25query(to_tsvector('english', %(words)s::text), 'solutions_bm25')
    ) AS place
    FROM solutions
    WHERE slug != %(slug)s AND {FILTERS} AND (words <@> to_bm25query(to_tsvector('english', %(words)s::text), 'solutions_bm25')) < 0
    ORDER BY place
    LIMIT 50
)
SELECT title, tags, frontend_id, difficulty, summary, code, failed_attempts, total_attempts
FROM by_meaning m
FULL JOIN by_words w USING (slug)
JOIN solutions USING (slug)
ORDER BY coalesce(1.0 / (60 + m.place), 0) + coalesce(1.0 / (60 + w.place), 0) DESC, slug
LIMIT %(limit)s
"""