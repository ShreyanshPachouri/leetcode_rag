# each list gives a solution 1 / (60 + its place), so agreeing lists win
HYBRID = """
WITH by_meaning AS (
    SELECT slug, row_number() OVER (ORDER BY embedding <=> %(vector)s::vector) AS place
    FROM solutions
    WHERE slug != %(slug)s
    ORDER BY place
    LIMIT 50
),
by_words AS (
    SELECT slug, row_number() OVER (
        ORDER BY words <@> to_bm25query(to_tsvector('english', %(words)s::text), 'solutions_bm25')
    ) AS place
    FROM solutions
    WHERE slug != %(slug)s
    ORDER BY place
    LIMIT 50
)
SELECT title, tags, frontend_id, difficulty, summary, code
FROM by_meaning m
FULL JOIN by_words w USING (slug)
JOIN solutions USING (slug)
ORDER BY coalesce(1.0 / (60 + m.place), 0) + coalesce(1.0 / (60 + w.place), 0) DESC, slug
LIMIT %(limit)s
"""