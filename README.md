# My DSA Memory

A RAG app over the 1,236 LeetCode problems I have solved in Java. Paste a new problem and it finds the ones I solved **with the same technique**, shows my own code, and gives hints based on how I solved them.

**[Live app](https://leetcoderag.vercel.app)** · [API docs](https://leetcode-rag-api.onrender.com/docs)

> The API runs on a free plan. If it is asleep, the first request takes about a minute.

## The problem

Two problems can share a technique and look nothing alike. One is about bananas, the other about shipping packages, and both are binary search on the answer.

Searching by the text of a problem finds similar *stories*. This app searches by the *idea* behind the solution. On 377 test problems, **79% of its suggestions share a technique tag with the new problem**, (4 of the 5 suggestions made by the app for every problem) against 68% when searching with the raw problem text and 21% when picking at random.

## Features

**Find similar problems**
- Paste a full problem statement and get the 5 closest problems I have solved, with my code.
- Matches stay hidden behind a spoiler button, because their techniques give the answer away.

**Hints, one at a time**

| Hint | What it gives |
|---|---|
| Nudge | A question about a fact in the statement |
| Past work | What I did in a similar problem that is worth remembering |
| Key idea | Why the solution works |
| Plan | 3 to 5 steps in plain words, never code |

- If none of my past problems is close, the app says so instead of forcing a link.
- If I have already solved the pasted problem, it can be left out of the hints, so my old solution doesn't give the answer away.

**Search my solutions**
- Filter by difficulty, topic, and "struggled" (3 or more failed attempts).
- Add free text, such as "shortest path with limited stops", to search by meaning within those filters.

## Architecture

```mermaid
flowchart TB
    subgraph offline["Offline: runs once on my machine"]
        LC["LeetCode GraphQL API"] -->|"accepted Java code, tags, failed attempts"| SQ[("SQLite (staging)")]
        SQ -->|"title + code"| SUM["Gemini writes a JSON summary"]
        SUM --> SQ
        SQ --> EMB["Embed techniques, key insight and signals"]
    end

    EMB --> PG[("Neon Postgres: solutions + vectors + BM25 index")]

    subgraph online["Online: every request"]
        UI["Next.js UI on Vercel"] <-->|"JSON"| API["FastAPI on Render"]
        API <-->|"guess, hints, query embedding"| GEM["Gemini API"]
    end

    API <-->|"hybrid search in one SQL query"| PG
```

| Part | Technology |
|---|---|
| UI | Next.js 16, React 19, TypeScript, Tailwind CSS 4, shadcn/ui |
| API | Python 3.12, FastAPI, Pydantic |
| Database | Neon (Postgres 18) with pgvector and BM25, plain SQL through psycopg 3 |
| LLM | Gemini 3.5 Flash-Lite |
| Embeddings | gemini-embedding-001, 768 dimensions |
| Hosting | Vercel (UI), Render (API) |

There is no LangChain and no ORM. The search is one SQL query, and the prompts are plain Python strings.

## How it works

### 1. Preparing my solutions

Raw code is a poor thing to search, so an LLM first turns each solution into a structured summary. For a sliding window solution it could look like this:

```json
{
  "techniques": ["variable sliding window"],
  "key_insight": "Adding an element can only break the condition and removing one can only repair it, so both ends move forward only.",
  "signals": ["asks for the longest contiguous part", "a limit on what the part may contain"],
  "approach": "Extends the right end and moves the left end while the window is invalid.",
  "time": "O(n)",
  "space": "O(1)"
}
```

- `techniques` must come from a fixed list of 61 names, so the same idea always gets the same name. Pydantic rejects anything else.
- `signals` describe the *problem*, not my solution. They are the link to a new problem, which has a statement but no solution yet.
- Only `techniques`, `key_insight` and `signals` are searched. The rest is for display and hints.

### 2. Finding similar problems

```mermaid
flowchart LR
    S["Problem statement"] --> G["Gemini guesses techniques, key insight and signals"]
    G --> V["Embedding search: top 50 by meaning"]
    G --> B["BM25 search: top 50 by words"]
    V --> R["Reciprocal Rank Fusion"]
    B --> R
    R --> T["Top 5 past solutions"]
```

A problem statement and a solution summary are different kinds of text, so comparing them directly works less well. Instead, the LLM first **guesses** what the solution's summary would look like, and the app searches with that guess. This is similar to HyDE (Hypothetical Document Embeddings).

The two result lists are merged with Reciprocal Rank Fusion. Each list gives a solution `1 / (60 + position)` points, so a solution that ranks well in both rises to the top.

### 3. Writing hints

```mermaid
sequenceDiagram
    actor U as Visitor
    participant W as Next.js UI
    participant A as FastAPI
    participant G as Gemini
    participant P as Postgres

    U->>W: Paste a problem, click Analyze
    W->>A: POST /similar {statement}
    A->>G: Guess techniques, key insight, signals
    G-->>A: Guess (checked with Pydantic)
    A->>G: Embed the guess
    G-->>A: 768 numbers
    A->>P: Hybrid search
    P-->>A: 5 closest solutions
    A-->>W: {guess, matches}
    U->>W: Ask for a hint
    W->>A: POST /hints {statement, numbers}
    A->>P: Load those solutions by number
    P-->>A: Summaries and code
    A->>G: Solve it, then write 4 hints
    G-->>A: Hints (checked with Pydantic)
    A-->>W: Hints, without the full solution
    W-->>U: One hint at a time
```

One LLM call writes all four hints. Its first field is the full solution, so the model has to solve the problem *before* it writes any hints. The server removes that field, so it never reaches the browser.

## Evaluation

I measured every search version on the same problems, so each design choice has a number behind it.

**Setup**
- I picked 400 of my solved problems at random. 377 are scored; the other 23 have only generic tags.
- A match is *good* if it shares at least one LeetCode topic tag with the test problem, ignoring Array, String and Matrix.
- LeetCode's tags are the answer key, so the LLM never sees them.
- The problem being tested is hidden from the search, so it can't find itself.

**Finding similar problems (top 5)**

| Version | Precision | Hit rate | MRR |
|---|---|---|---|
| Random picking | 0.21 | 0.64 | - |
| Baseline: embed the raw statement | 0.68 | 0.94 | 0.82 |
| LLM guess + BM25 | 0.73 | 0.96 | 0.85 |
| LLM guess + embeddings | 0.78 | 0.97 | 0.90 |
| **LLM guess + hybrid (in the app)** | **0.79** | **0.98** | **0.89** |

- **Precision:** the share of the 5 matches that are good.
- **Hit rate:** how often at least one of the 5 is good.
- **MRR:** 1 divided by the position of the first good match, averaged.

**What I learned**
- **The guess is the real improvement.** With the same embedding search, it raised precision from 0.68 to 0.78.
- **Hybrid search is about the same as embeddings alone.** I had decided beforehand to use it unless its precision was lower.
- **I left out a reranker.** This test can't reliably measure gains that small.

**Finding the exact same problem**

With nothing hidden, I also checked how often the app finds my own solution from the statement alone:

| Position of my solution | Share of 377 problems |
|---|---|
| 1st | 85% |
| In the top 5 | 97% |

**Limits**
- One shared tag is a generous rule, and random picking already gets a hit rate of 0.64. Precision is the number to trust.
- LeetCode's tags aren't perfect.
- Gemini may have seen these problems during training.
- The test covers finding similar problems, not short text searches over my solutions.
- I checked the hints by hand on a small set. In the last 9, every solution had the right idea, but 3 nudges gave too much away and 1 pointed the wrong way.

## Design decisions

| Decision | Why |
|---|---|
| Search summaries, not code | Code for the same technique can look very different, but its key insight reads alike |
| Postgres for everything | Vectors, BM25 and filters run in one query, with no separate vector database to keep in sync |
| No vector index | With 1,236 rows, exact search is fast enough and misses nothing |
| Filters run inside both searches | Filtering after the top 50 could leave few or no results |
| FastAPI, not Express | The evaluation is in Python, so the app runs the same search query that was measured |
| `/hints` accepts problem numbers, not code | The server loads my code itself, so nobody can slip their own text into the prompt as my past work |
| 30 AI requests per visitor per day | One visitor can't use up the free Gemini quota. Searching with filters only is free |
| Problem statements are not stored or published | They belong to LeetCode. The repo and database hold only my code and generated summaries |

## API

| Route | Input | Returns |
|---|---|---|
| `GET /solutions` | `difficulty`, `tag`, `min_failed`, `text` (all optional) | Up to 20 solutions |
| `POST /similar` | `{statement}`, 100 to 10,000 characters | `{guess, matches}`, closest first |
| `POST /hints` | `{statement, numbers}`, up to 5 problem numbers | `{nudge, past_problem, past_work, key_idea, plan}` |

Errors come back in `detail`: `422` for bad input, `429` for the daily limit, and `503` when Gemini fails or its quota is used up.

```bash
curl "https://leetcode-rag-api.onrender.com/solutions?difficulty=Medium&min_failed=3"
```

## Database

The app reads one table:

```mermaid
erDiagram
    SOLUTIONS {
        text slug PK
        text frontend_id "LeetCode number"
        text title
        text difficulty
        text_array tags "LeetCode's own tags"
        int failed_attempts
        jsonb summary "written by the LLM"
        text code "my Java solution"
        vector embedding "768 dimensions"
        tsvector words "generated from summary, BM25 index"
    }
```

## Project structure

```text
scraper/      LeetCode → SQLite
enrichment/   everything that calls the LLM: summaries, guesses, hints, prompts
search/       embeddings, BM25, hybrid search, loading data into Postgres
evaluation/   test set, metrics, and the script that scores each version
api/          FastAPI routes and the daily limit
web/          Next.js UI
```

## Run it with your own solutions

My data isn't in the repo, so you build the database from your own LeetCode account. The summary step reads **Java** solutions only.

You need Python 3.12+, Node.js, a [Gemini API key](https://aistudio.google.com/apikey), and a [Neon](https://neon.tech) database. It has to be Neon, because the BM25 search uses its `lakebase_text` extension.

**1. Install**

```bash
git clone https://github.com/ShreyanshPachouri/leetcode_rag.git
cd leetcode_rag
python -m venv .venv
source .venv/bin/activate        # Git Bash on Windows: source .venv/Scripts/activate
pip install -r requirements.txt
```

**2. Create `.env` in the repo root**

```bash
GEMINI_API_KEY=...
DATABASE_URL=postgresql://...
LEETCODE_USERNAME=...
LEETCODE_SESSION=...    # the LEETCODE_SESSION cookie from your browser
LEETCODE_CSRF=...       # the csrftoken cookie
```

The two cookies give access to your LeetCode account, so never commit this file.

**3. Build the database** (from the repo root)

```bash
python scraper/check_auth.py          # checks that the cookies work
python scraper/fetch_problems.py      # your solved problems
python scraper/fetch_submissions.py   # your code and failed attempts
python enrichment/run_batch.py        # one LLM summary per solution
python search/schema.py               # creates the table in Neon
python search/load.py                 # SQLite → Neon
python search/embed_all.py            # embeddings
python search/bm25.py                 # BM25 column and index
```

If a free Gemini quota runs out, the summary and embedding scripts save their progress. Run them again the next day and they continue.

**4. Start the API**

```bash
python -m uvicorn api.main:app --reload
```

**5. Start the UI** (in a second terminal)

```bash
cd web
npm install
echo "NEXT_PUBLIC_API_URL=http://127.0.0.1:8000" > .env.local
npm run dev
```

Open http://localhost:3000.

**6. Run the evaluation** (optional)

The test set in the repo lists my problems, so pick your own first. This needs more than 400 summarised solutions.

```bash
rm evaluation/heldout.json
python evaluation/pick.py
python evaluation/pick_more.py
python scraper/fetch_statements.py    # saved in data/, which is gitignored
python evaluation/guess_all.py
python evaluation/run.py hybrid       # or: baseline, guess, keyword
```
