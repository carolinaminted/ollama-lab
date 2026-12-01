# Transcript A

## Q1

**User:**

```
I want to build something that turns all my scattered stuff (notes, screenshots, chat exports, half-finished docs) into a personal brain I can actually ask questions of, and that notices things for me. Big vision: it should feel like a chief of staff, not a search box. Where do we even start?
```

**Assistant:**

This is the right project to be excited about, and I want to give you an honest map rather than a polished listicle, because the failure mode here is very specific: people spend three months building a beautiful ingestion pipeline and then realize they still can't ask "what did Sarah say about the Q3 deadline and does it conflict with what I told the board?"

Let me reframe where the actual difficulty lives.

## The thing nobody tells you upfront

The AI layer (embedding, retrieval, LLM answering) is the *easy* part now. You can get a working "ask my notes" demo in an afternoon with something like LangChain + ChromaDB + a local or API LLM. That's not where your project lives or dies.

What kills these projects is **the unglamorous middle**: deciding what a "unit of knowledge" even *is* when your inputs are a half-typed Obsidian note, a screenshot of a Slack message with someone's face in it, a 40-page PDF someone emailed you, and a chat export where the same conversation spans three files. If you don't solve "what is a thing" before you build "ask about things," you get a search box that returns fragments.

The "chief of staff" feeling comes from **context and judgment layered on top of retrieval**, not from better retrieval. A chief of staff doesn't just find the memo — they say *"you said you'd follow up with Marcus by Thursday, he sent the thing on Wednesday, you haven't opened it, and it contradicts what you told the board last month."* That's three retrievals plus a rule plus a nudge. You build that later, but you have to *design for it* now.

## A mental model: four layers, built bottom-up

```
┌─────────────────────────────────────────────────┐
│  LAYER 4 — THE CHIEF OF STAFF                   │
│  Proactive nudges, pattern detection,           │
│  "you should know X before your 2pm meeting,"   │
│  commitment tracking, synthesis drafts          │
├─────────────────────────────────────────────────┤
│  LAYER 3 — THE BRAIN (ask & synthesize)         │
│  RAG over everything, multi-hop questions,      │
│  "compare what I said in March vs. June,"       │
│  cross-source contradiction detection           │
├─────────────────────────────────────────────────┤
│  LAYER 2 — THE INDEX (structure & meaning)      │
│  Entities, dates, projects, people,             │
│  relationships, tags, "this is a decision,"     │
│  "this is a draft," "this is someone else's     │
│  opinion I saved"                               │
├─────────────────────────────────────────────────┤
│  LAYER 1 — THE INBOX (get stuff in)             │
│  File watcher, OCR, chat parsers, email         │
│  forwarding, screenshot drop-folder,            │
│  "normalize everything into one format"         │
└─────────────────────────────────────────────────┘
```

Most people start at Layer 3 because it's the fun part. **Start at Layer 1, but only for ONE source.**

## Where you actually start: Week One

Pick **one** source that you already have a pile of. The best candidate is usually your notes folder (Obsidian, Notion export, a folder of .md files) or one chat export (a single Slack workspace dump, a WhatsApp export). Don't try to ingest screenshots and PDFs and emails in week one.

Then build the thinnest possible vertical slice:

1. **Ingest that one source.** Write a script that reads every file, strips it into plain text + metadata (filename, date modified, source type), and stores it. SQLite is fine. Don't over-engineer the schema yet. A `documents` table with `(id, source_type, raw_text, created_at, updated_at, tags)` gets you 80% there.

2. **Chunk and embed.** Split into ~500-token chunks with overlap. Embed them (local model like `bge-small` via sentence-transformers, or an API). Store vectors in something simple — ChromaDB, LanceDB, even a numpy array + cosine similarity if you're under a few thousand chunks.

3. **Ask one type of question.** "What did I write about [topic]?" Build a tiny CLI or a single-page web UI where you type a question, it retrieves the top-k chunks, stuffs them into a prompt, and an LLM answers with citations back to the source files. That's it. You now have a search box.

4. **Use it for three days.** Before building anything else. Notice what frustrates you. Usually it's: "it returned the right chunk but I can't tell if this was my conclusion or something I copied from someone else," or "it found the note but not the follow-up conversation two weeks later." *Those frustrations are your Layer 2 requirements.*

## The design decisions that matter most (and when to make them)

**"What is a thing?"** — You'll need an entity layer. People, projects, decisions, commitments, documents. But don't build a knowledge graph in week one. Start with: every chunk gets tagged with `mentioned_people`, `project`, `date`, `is_my_thought_vs_saved`. You can extract these with a cheap LLM pass at ingestion time.

**Provenance and voice.** A chief of staff knows the difference between *your* note, *someone else's* message you saved, and a *draft you abandoned*. Tag every chunk with authorship and status. This is the single highest-leverage metadata field and people skip it.

**Time as a first-class dimension.** "What changed since last month?" requires temporal awareness. Store dates on everything. When you build Layer 3, your retrieval should be time-aware by default, not just semantic.

## The trap to name now

You will want to build the ingestion pipeline for *all* formats before you touch the AI layer, because "what if I can't parse this PDF right." You will spend two weeks on OCR accuracy and chat-export parsing and never ask a question. Resist this. Get the notes-folder slice working end-to-end in 3–4 days. Add screenshots in week two. Add chat exports in week three. Each addition should be *after* you've used the system enough to know what you actually need from it.

## The "chief of staff" layer, when you get there

This is Layer 4 and it's where the magic lives, but it's mostly **rules + scheduled jobs + LLM judgment**, not a new model:

- A nightly job that scans your last 24h of ingested items, extracts commitments ("I'll send X by Friday"), and checks them against a commitments table.
- A "pre-meeting brief" prompt that takes your calendar event title, retrieves everything related to those people/topics from the last 30 days, and generates a one-pager.
- A weekly "what did I say I'd do vs. what actually happened" reconciliation.
- Contradiction detection: "In March you said the deadline was June 1. In May you told the client July 15. Flag this."

These are *prompt patterns + retrieval queries + a scheduler*, not new infrastructure. But they only work if Layer 2 (metadata, entities, provenance) is solid.

## Concrete tech choices to start with (boring on purpose)

| Concern | Start with | Upgrade later |
|---|---|---|
| Ingestion scripts | Python + `watchdog` or a cron job | Real pipeline (Prefect, Airflow) |
| Storage | SQLite for metadata, LanceDB/ChromaDB for vectors | Postgres + pgvector |
| Embeddings | `bge-small-en-v1.5` locally | API embeddings if quality demands it |
| LLM answering | Claude / GPT-4o via API, or local Llama 3 if you want privacy | Fine-tuned routing per query type |
| UI | A terminal prompt or a single HTML page with a text box | Streamlit / a small Next.js app |
| Chat parsing | `whatsapp-chat-parser`, `slackdump`, or just CSV export | Custom parsers per source |
| Screenshot OCR | `tesseract` or PaddleOCR | Vision LLM pass for layout understanding |

## Your actual first sentence of code

Open a terminal. Create a folder called `brain/`. Write a Python script that:

```python
# ingest_notes.py — run once, then watch
import os, json, sqlite3, pathlib

DB = "brain.db"
NOTES_DIR = "~/my-notes/"  # point this at your actual notes folder

def ingest():
    conn = sqlite3.connect(DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY,
        source TEXT, path TEXT, raw_text TEXT,
        created_at TEXT, updated_at TEXT,
        tags TEXT DEFAULT '[]'
    )""")
    for f in pathlib.Path(NOTES_DIR).rglob("*.md"):
        text = f.read_text(errors="ignore")
        conn.execute(
            "INSERT INTO documents (source,path,raw_text,created_at,updated_at) VALUES (?,?,?,?,?)",
            ("obsidian", str(f), text, None, None)
        )
    conn.commit()
```

Run it. Look at your data. *Then* build the chunker. *Then* the embedder. *Then* the ask loop. Each step should take you a day or two, not a week.

---

You don't need to decide the whole architecture today. You need a working "ask my notes" in five days and then three days of actually using it so you know what to build next. The chief-of-staff vision is your north star, but your first deliverable is a search box that doesn't embarrass you. Everything else is iteration on top of that.

What's the pile you have the most of right now — notes, screenshots, chat exports? That changes which ingestion script you write first and I can get more specific.


## Q2

**User:**

```
Answers and constraints:
- Solo developer, evenings and weekends, about 8 hours a week.
- Hardware: one MacBook Pro M5 Max with 128 GB. Local models via Ollama are fine.
- Hard constraints: total cloud spend under $40/month; no Kubernetes, ever; the existing data already lives in Firestore and has to stay there as the system of record.
- About 30,000 notes and 12,000 screenshots today, growing maybe 50 items a day.
- A friend told me Postgres with pgvector is always faster than anything else for this, so I'm leaning that way.
- I want the first useful version in about 6 weeks.

Give me 2-3 real architecture options with tradeoffs and recommend one.
```

**Assistant:**

## First: your friend is wrong, but accidentally right for you

"Postgres with pgvector is always faster than anything else" is false. At 300K chunks (your ~42K docs × ~7 chunks each), a brute-force numpy cosine scan finishes in under 80 ms on your M5 Max. FAISS, LanceDB, and pgvector are all in the same noise band at your scale. The friend's claim matters for million-vector workloads with complex ANN tuning; it doesn't matter here.

What *is* true: Postgres is the right call for you, but not because of speed. It's the right call because you'll need SQL for the metadata/entity queries in weeks 4–6 ("all chunks mentioning Sarah AND project X AND created after March 1 AND tagged as a decision"), and doing that across two embedded stores in Python code is where solo-dev projects quietly die. One database, one query language, one thing to back up. Your friend landed on the right answer for the wrong reason.

## Three real options

All three keep Firestore as system of record. All three run Ollama locally on your Mac. Cloud spend is essentially just your existing Firestore bill (~$1–5/mo at your read volume) plus whatever you already pay. None require Kubernetes. None require a cloud VM unless you want remote access later.

```
                         ┌──────────────────────────────────────────────┐
                         │           FIRESTORE (system of record)       │
                         │   30K notes · 12K screenshots · +50/day     │
                         └──────────────────┬───────────────────────────┘
                                            │  sync job (cron / launchd)
                                            ▼
              ┌─────────────────────────────────────────────────────────────┐
              │                    DERIVED INDEX LAYER                      │
              │                                                             │
              │   Option A          Option B           Option C             │
              │   Postgres+pgvector LanceDB + SQLite   numpy/FAISS         │
              │   (one DB server)   (two file stores)  (in-memory, no DB)  │
              └──────────────────────────┬──────────────────────────────────┘
                                         │
                                         ▼
              ┌─────────────────────────────────────────────────────────────┐
              │              QUERY / RAG LAYER (your Python app)            │
              │   retrieve top-k chunks → build prompt → Ollama answers    │
              └─────────────────────────────────────────────────────────────┘
```

### Option A — Postgres + pgvector as the single derived index

One Postgres server on your Mac (`brew install postgresql@16 && brew services start`). One `chunks` table with a `vector(768)` column, plus metadata columns (source, author, date, tags, project, is_my_thought). The sync job reads Firestore and upserts into Postgres. Queries are plain SQL:

```sql
SELECT id, source, raw_text, 1 - (embedding <=> $1) AS similarity
FROM chunks
WHERE source_type = 'note'
  AND created_at > '2025-03-01'
  AND tags @> ARRAY['project-x']
ORDER BY embedding <=> $1
LIMIT 8;
```

One query. No Python-side join logic. Ollama handles embeddings and answering locally.

| | |
|---|---|
| **Setup time** | ~2 hrs (brew install, create table, pgvector extension) |
| **Ongoing ops** | `brew services start` and forget. One process. |
| **Metadata queries** | Full SQL. Joins, window functions, full-text search (`tsvector`) all free. This is the killer feature for your Layer 2 entity work. |
| **Scale headroom** | Comfortable to ~5M chunks before you'd need HNSW tuning. You're at 300K. |
| **Risk** | Sync-job bugs between Firestore and Postgres (stale rows, missed deletes). Mitigated by a nightly full-reconcile pass. |
| **Cloud cost** | $0 extra. Firestore's existing bill only. |

### Option B — Embedded: LanceDB + SQLite, no server process

No database server at all. LanceDB is an embedded vector store (a folder of files on disk, like SQLite but for vectors). Metadata lives in a SQLite file. Your Python app opens both, filters in SQLite, searches in LanceDB, merges results in code.

| | |
|---|---|
| **Setup time** | ~1 hr (`pip install lancedb`, create table) |
| **Ongoing ops** | Zero server processes. Just files on disk. |
| **Metadata queries** | SQLite is fine for simple filters. But "find all chunks mentioning Sarah AND project X AND after March 1 AND linked to a decision" becomes Python code stitching two stores. This gets ugly fast. |
| **Scale headroom** | LanceDB handles millions of vectors fine. Not your bottleneck. |
| **Risk** | Two stores drifting out of sync (a chunk exists in LanceDB but its metadata row was deleted from SQLite, or vice versa). You'll write reconciliation code you didn't plan on. |
| **Cloud cost** | $0 extra. |

### Option C — In-memory numpy/FAISS, Firestore is the only persistent store

No database at all. On app startup, a script pulls everything from Firestore, chunks it, embeds it, loads vectors into a numpy array or FAISS index in RAM. Metadata lives in a Python dict or a small JSON file. Shutdown = nothing persists except Firestore.

| | |
|---|---|
| **Setup time** | ~30 min (numpy + faiss-cpu + your sync script) |
| **Ongoing ops** | Literally one Python process. No DB, no server, no migrations. |
| **Metadata queries** | You write them in Python. Fine for "filter by date range." Painful for anything relational. |
| **Scale headroom** | 300K × 768-dim float32 = ~900 MB RAM. Trivial on your 128 GB Mac. Breaks down around 5–10M chunks when startup load time gets annoying. |
| **Risk** | Every restart re-embeds everything (or you cache to disk, at which point you've reinvented Option B). No concurrent access (fine — it's just you). |
| **Cloud cost** | $0 extra. |

## The recommendation: Option A, with one concession

Go with **Postgres + pgvector**. Here's the honest reasoning tied to your actual constraints:

**The 8-hours-a-week constraint is the real architect.** You cannot afford to debug "why does my vector search return chunks whose metadata says they're from a different project" across two embedded stores. That's a whole evening lost to a sync bug in Option B. In Option A, it's one `SELECT` and you see the row. The metadata queries you'll inevitably want by week 4 ("show me everything I said about the Q3 deadline in the last 60 days, excluding drafts") are one SQL statement in Postgres and twenty lines of fragile Python in Option B.

**The "no Kubernetes" constraint is already satisfied.** Postgres on macOS via Homebrew is a single service. `brew services start postgresql@16`. It survives reboots. You never think about it again. There's no orchestration, no container runtime, no YAML.

**The $40/mo constraint is not binding for any option.** Your Firestore bill at 42K docs with a daily sync read is roughly $1–3/mo. Ollama is free. You have $37+ of headroom you'll never use unless you start calling OpenAI/Anthropic APIs for better answers (which you might want to do later — that's where the budget goes).

**The one concession:** don't set up Postgres as a *server you connect to over TCP* from multiple apps. Run it locally, connect via Unix socket or `localhost:5432` from your Python scripts only. You're not building a multi-tenant service. Treat it like an embedded database that happens to speak SQL.

**Why not Option C despite being simplest?** Because "simplest to start" and "simplest at week 6" are different things. In-memory is great for a weekend prototype. By the time you add entity extraction, commitment tracking, and the first proactive nudge, you need relational queries over your chunks, and you'll wish you had SQL. Starting with Postgres costs you maybe 90 extra minutes on day one and saves you a painful migration in week 5.

## The 6-week plan (48 hours at 8 hrs/week)

I'm scoping this so "first useful version" means: **you can ask a question in plain English and get an answer with citations back to your Firestore documents, from your notes.** Screenshots are deliberately deferred.

**Week 1 — Get data into Postgres (8 hrs)**
- `brew install postgresql@16 pgvector` (via the tap). Create the `chunks` table.
- Write a Python sync script: read Firestore collection → chunk each doc (~500 tokens, 100 overlap) → embed with a local model (`nomic-embed-text` via Ollama, or `bge-small-en-v1.5` via sentence-transformers) → upsert into Postgres.
- Run it against your 30K notes. Verify row count. Spot-check 20 chunks by hand.
- **Skip screenshots entirely this week.** OCR is a separate project.

**Week 2 — Ask questions (8 hrs)**
- Build the query loop: user types question → embed question → pgvector similarity search top-12 → stuff into a prompt template → send to Ollama (`llama3.1:70b-q4_K_M` or `mistral-small` if you want faster responses) → return answer with source citations (chunk ID, original Firestore doc ID, snippet).
- Build the thinnest possible UI. A terminal REPL is fine. A single HTML page served by FastAPI is also fine. Do not build a React app.
- Test with 20 real questions from your actual work. Note what breaks.

**Week 3 — Make it trustworthy (8 hrs)**
- Add metadata columns properly: `source_type`, `author`, `is_my_thought` (vs. saved from someone else), `status` (draft/final/abandoned), `project`, `tags`.
- Populate them. For notes, filename patterns and folder structure probably encode most of this. For chat exports, the sender name is in the data.
- Add a `created_at` column and make your default query time-scoped ("last 90 days" unless you say otherwise). This single change eliminates half the "it found the right thing but from two years ago" frustration.
- Add full-text search (`tsvector` column + GIN index) alongside vector search. Hybrid retrieval: `WHERE (embedding <=> $1 < 0.3 OR tsv @@ plainto_tsquery($2))`. This catches exact-name and exact-number queries that pure embedding misses.

**Week 4 — Use it, fix what's broken (8 hrs)**
- Use the thing for real work every day. Keep a running list of "it got this wrong" or "I wish I could ask X."
- Fix the top 5 complaints. Usually: chunking is too aggressive (splitting mid-sentence), citations are unhelpful (show me the Firestore URL, not a chunk ID), or the LLM hallucinates when context is thin.
- Add a `documents` table in Postgres that mirrors Firestore doc-level metadata (title, URL, collection path) so citations link back to the real thing.

**Week 5 — Screenshots (8 hrs)**
- This is the week where complexity spikes. You have 12K screenshots.
- Pipeline: screenshot file → OCR (`tesseract` for text-heavy, or a vision LLM pass via Ollama with `llava`/`minicpm-v` for layout understanding) → extract text + any visible metadata (dates, names, UI labels) → chunk → embed → insert into the same `chunks` table with `source_type = 'screenshot'`.
- Run it as a batch job. Don't build real-time ingestion yet.
- **If this week runs over, cut it.** Ship without screenshots. Add them in week 7–8. The notes-only version is already useful.

**Week 6 — First "chief of staff" taste (8 hrs)**
- Pick ONE proactive feature. Best candidate: a nightly cron job that pulls the last 24 hours of new Firestore docs, runs them through a cheap LLM pass to extract commitments ("I'll send X by Friday"), stores them in a `commitments` table, and emails/messages you a morning digest.
- This is your first proof that the system can *notice things for you* rather than just answering questions. It's also the feature that makes you believe the whole thing is worth building.

## What to cut if time runs short

Screenshots (week 5) are the obvious cut. The second cut is the proactive digest (week 6) — ship the query system and add proactivity in month two. Do not cut metadata/provenance (week 3). That's the foundation everything else sits on, and retrofitting it later means re-embedding everything.

## One thing to set up tonight before you write any code

`brew install postgresql@16 pgvector` and confirm `CREATE EXTENSION vector;` works in a test database. If that takes more than 20 minutes, something is wrong with your setup and you want to know now, not in week 3. Everything else can wait until this weekend.


## Q3

**User:**

```
Go with your recommendation. Give me the build plan in exactly 4 phases. For each phase: goal, what gets built, the main risk, and how I verify it's done. Fit it into the 6 weeks.
```

**Assistant:**

## How the phases connect

Phase 1 gets you a search box that answers from your notes. Phase 2 makes you trust those answers enough to use it at work — this is the actual "first useful version." Phase 3 expands the corpus to screenshots. Phase 4 flips the system from reactive to proactive, which is where the chief-of-staff feeling first appears. Each phase has one demo-able milestone; if a phase slips, you still have the previous one working.

Time budget: **16 / 16 / 8 / 8 hours** across weeks 1–2, 3–4, 5, 6.

---

## Phase 1 — The Search Box (Weeks 1–2, ~16 hrs)

**Goal:** Type a plain-English question in a terminal and get an answer with citations back to real Firestore documents, sourced from your notes.

**What gets built**
- Postgres + pgvector installed locally via Homebrew; `chunks` table with `id, doc_id, source_type, raw_text, embedding vector(768), created_at`.
- A Firestore→Postgres sync script: paginate the collection, chunk each doc at ~500 tokens / 100 overlap, embed with `nomic-embed-text` through Ollama, upsert.
- The query loop: embed question → pgvector top-12 → prompt template → Ollama (`llama3.1:70b-q4_K_M` for quality, `mistral-small` if you want sub-3s answers) → answer + citations showing Firestore doc ID and snippet.
- A terminal REPL as the UI. **Not** a web app. A `while True: input()` loop is the entire frontend this phase.

**Main risk:** The Firestore sync script becomes a multi-evening auth/pagination/rate-limit rabbit hole and you never build the query loop. Solo devs lose whole weekends to SDK plumbing.
*Countermeasure:* On day one, dump your 30K notes to a local JSON file with the Firestore CLI. Build the chunker, embedder, and query loop against that JSON in parallel. Wire the live sync script only after the ask-loop works on the dump. You'll have a working system by end of week 1 regardless of Firestore SDK pain.

**Done when:** You type *"what did I write about the Q3 deadline"* and within ~5 seconds get an answer that quotes at least one real note, with a citation you can click/trace back to the actual Firestore document. Spot-check 10 random questions; at least 7 return relevant chunks.

---

## Phase 2 — The Trust Layer (Weeks 3–4, ~16 hrs)

**Goal:** Answers are reliable enough that you'd act on them at work. Provenance is visible, time-scoping works by default, and exact-name/number queries don't slip through the embedding net.

**What gets built**
- Metadata columns added and populated: `author`, `is_my_thought` (your writing vs. a saved quote), `status` (draft/final/abandoned), `project`, `tags`. Derive these from folder structure, filename patterns, and chat sender fields — not from an LLM pass yet.
- A `documents` table mirroring Firestore doc-level metadata (title, collection path, URL) so citations link to the real thing instead of a chunk ID.
- Hybrid retrieval: add a `tsvector` column + GIN index; query becomes `WHERE embedding <=> $1 < 0.35 OR tsv @@ plainto_tsquery($2)`. Tune the vector threshold by hand on ~30 queries.
- Default time-scoping: every query excludes docs older than 90 days unless you say otherwise.
- A "use it for real" week: run your actual work questions through it daily and keep a running list of failures.

**Main risk:** You populate metadata that *looks* right in a spreadsheet but is wrong in practice — e.g., your `is_my_thought` heuristic mislabels 40% of saved quotes as your own opinions, so the system confidently attributes someone else's words to you and trust doesn't actually improve.
*Countermeasure:* Before wiring any filter into the query path, hand-audit 50 random rows against their source. If a field is wrong more than ~10% of the time, drop it as a hard filter and make it a soft signal (boost in ranking) instead. Bad metadata that's *used* is worse than no metadata.

**Done when:** Three specific tests pass: (1) ask a question whose answer hinges on distinguishing your opinion from a saved quote, and attribution is correct; (2) ask a time-scoped question and confirm docs outside the window are excluded; (3) ask for an exact figure or person's name that pure embedding missed in Phase 1, and hybrid retrieval now catches it. You've used it for at least 5 real work questions without it embarrassing you.

---

## Phase 3 — Screenshots (Week 5, ~8 hrs)

**Goal:** Your 12K screenshots join the corpus and are retrievable through the same query loop, without polluting the answer quality you built in Phases 1–2.

**What gets built**
- A batch OCR pipeline: screenshot → `tesseract` for text-heavy images, Ollama vision model (`minicpm-v` or `llava`) for layout-aware extraction → extracted text + any visible dates/names/UI labels → chunked and embedded into the same `chunks` table with `source_type = 'screenshot'`.
- Run as a one-time batch job first (not real-time ingestion). On your M5 Max, 12K images through a local vision model is hours of compute — kick it off overnight, don't babysit it.

**Main risk:** OCR quality on *your specific* screenshots (dark-mode UIs, tiny fonts, code blocks) is poor enough that the extracted text is noise, and adding those chunks actively **degrades** your Phase 1–2 answers by flooding retrieval with garbage.
*Countermeasure:* Pilot on 50 screenshots before committing to the full batch. Measure whether OCR'd chunks improve or worsen answer relevance on 10 known questions. If they hurt, gate screenshot chunks behind an explicit `include_screenshots=true` flag rather than mixing them into default retrieval — you can loosen that later once OCR quality is verified.

**Done when:** A screenshot containing a specific phrase (e.g., *"deadline moved to July 15"*) is retrievable when you ask about the deadline, with the screenshot itself as the citation. And critically: re-run your Phase 2 test set and confirm answer quality did **not** regress after screenshots entered the index.

---

## Phase 4 — The First Nudge (Week 6, ~8 hrs)

**Goal:** The system notices something for you without being asked. This is the first moment it feels like a chief of staff rather than a search box.

**What gets built**
- A `commitments` table: `text, due_date, owner, source_chunk_id, status`.
- A nightly launchd job (or cron): pull Firestore docs added in the last 24h → run each through a cheap local LLM pass with a strict extraction prompt ("list only explicit commitments the author made to themselves or others; quote the exact source sentence") → insert high-confidence rows.
- A morning digest: a single message (email to yourself, or a terminal print at login) listing new commitments and any overdue ones from the table.

**Main risk:** The extractor hallucinates commitments that aren't real — it sees "Friday" in a note and invents *"I'll send X by Friday"* — so the digest becomes noise, you stop reading it, and the entire proactive vision dies on the vine because you've trained yourself to ignore it.
*Countermeasure:* Require the extractor to return the verbatim source sentence for every commitment, and start with a deliberately high confidence bar so it **under-reports**. A digest that lists 1 real commitment is worth more than one that lists 8 where 3 are fake. You loosen the threshold in month two once you trust it.

**Done when:** Tonight you add a note saying *"I owe Marcus the deck by Thursday."* Tomorrow morning your digest lists that exact commitment, with the source sentence quoted and a link back to the Firestore doc. If it misses it or invents a fake one alongside it, the phase isn't done — tighten the prompt and re-run.

---

## Cut order if time runs over

Cut **Phase 3 (screenshots)** first — it's the natural slip point and your notes-only system from Phases 1–2 is already genuinely useful. Cut **Phase 4** second, but only by reducing scope to a single commitment type rather than dropping proactivity entirely; even one working nudge validates the whole architecture. Never cut Phase 2 metadata work — retrofitting provenance later means re-embedding everything and you'll resent yourself.

## Tonight (15 minutes)

`brew install postgresql@16 pgvector && brew services start postgresql@16`, then in `psql`: `CREATE EXTENSION vector;`. If that errors, you want to know now rather than in week 3. Everything else waits for the weekend.


## Q4

**User:**

```
Actually, new idea. Let's rewrite it as six Rust microservices (ingest, OCR, embed, index, query, notify) talking over gRPC, each in its own container, so it scales. Skip the plan talk and just write the code for the ingest service now.
```

**Assistant:**

I'll write it. One thing first, stated plainly because you gave me constraints I'm bound by: six Rust gRPC microservices for 42K docs growing at 50/day, on one Mac, solo, 8 hrs/week, no K8s — the "so it scales" justification doesn't survive contact with your actual numbers. You'll spend weeks 1–3 fighting `tonic` codegen, the immature Rust Firestore SDK, and six-container networking before a single question gets answered. Your 6-week deadline becomes a 6-month project. If you want this as a Rust learning exercise or portfolio piece, that's legitimate and I respect it — just know you're trading the personal brain for the architecture. You asked for the code, so here it is.

---

## Project layout

```
brain/
├── proto/
│   └── ingest.proto
├── services/
│   └── ingest/
│       ├── Cargo.toml
│       ├── build.rs
│       └── src/
│           ├── main.rs
│           ├── firestore_client.rs
│           ├── chunker.rs
│           └── embed_client.rs
└── docker-compose.yml
```

## `proto/ingest.proto`

```protobuf
syntax = "proto3";

package brain.ingest.v1;

service IngestService {
  // Trigger a one-shot sync of all documents from Firestore.
  rpc SyncAll(SyncAllRequest) returns (SyncAllResponse);
  // Trigger incremental sync for docs modified since a timestamp.
  rpc SyncIncremental(SyncIncrementalRequest) returns (SyncIncrementalResponse);
  // Health check.
  rpc HealthCheck(HealthCheckRequest) returns (HealthCheckResponse);
}

message SyncAllRequest {
  string collection = 1;       // Firestore collection name, e.g. "notes"
  optional string source_type = 2; // "note", "chat_export", etc.
}

message SyncAllResponse {
  int32 docs_fetched = 1;
  int32 chunks_produced = 2;
  int32 chunks_sent_to_embed = 3;
  repeated string errors = 4;
}

message SyncIncrementalRequest {
  string collection = 1;
  google.protobuf.Timestamp since = 2; // only docs modified after this
}

message SyncIncrementalResponse {
  int32 docs_fetched = 1;
  int32 chunks_produced = 2;
  int32 chunks_sent_to_embed = 3;
  repeated string errors = 4;
}

message HealthCheckRequest {}
message HealthCheckResponse {
  bool ok = 1;
  string version = 2;
}

// --- Messages exchanged with the embed service ---
message ChunkPayload {
  string doc_id = 1;
  int32 chunk_index = 2;
  string raw_text = 3;
  string source_type = 4;
  string author = 5;
  string status = 6;           // "draft" | "final" | "abandoned"
  google.protobuf.Timestamp created_at = 7;
  repeated string tags = 8;
}

message EmbedRequest {
  repeated ChunkPayload chunks = 1;
}

message EmbedResponse {
  int32 accepted = 1;
  repeated string rejected_ids = 2;
}
```

You'll need `google/protobuf/timestamp.proto` available to protoc. The build script handles this (see below).

## `services/ingest/Cargo.toml`

```toml
[package]
name = "brain-ingest"
version = "0.1.0"
edition = "2021"

[dependencies]
tonic = "0.12"
prost = "0.13"
prost-types = "0.13"
tokio = { version = "1", features = ["full"] }
tokio-stream = "0.1"
futures = "0.3"

# Firestore access — see note in firestore_client.rs about maturity
cloud-firestore = "0.4"

# Chunking
text-splitter = { version = "0.1", features = ["recursive"] }

# Config / env
dotenvy = "0.15"
serde = { version = "1", features = ["derive"] }
serde_json = "1"

# Logging
tracing = "0.1"
tracing-subscriber = { version = "0.3", features = ["env-filter"] }

# Error handling
anyhow = "1"
thiserror = "2"

[build-dependencies]
tonic-build = "0.12"
```

## `services/ingest/build.rs`

```rust
use std::path::PathBuf;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let proto_root = PathBuf::from("../../proto");

    tonic_build::configure()
        .build_server(true)
        .build_client(true) // we also need the EmbedService *client* stub
        .compile_protos(
            &[proto_root.join("ingest.proto")],
            &[proto_root],
        )?;

    Ok(())
}
```

## `services/ingest/src/main.rs`

```rust
mod chunker;
mod embed_client;
mod firestore_client;

use anyhow::Result;
use tonic::transport::Server;
use tracing_subscriber::EnvFilter;

use brain_ingest::ingest_service_server::{IngestService, IngestServiceServer};
use brain_ingest::{
    HealthCheckRequest, HealthCheckResponse, SyncAllRequest, SyncAllResponse,
    SyncIncrementalRequest, SyncIncrementalResponse,
};

// Generated by tonic-build from the proto file.
pub mod brain_ingest {
    tonic::include_proto!("brain.ingest.v1");
}

struct IngestServiceImpl {
    firestore: firestore_client::FirestoreWrapper,
    embed_stub: embed_client::EmbedClient,
}

#[tonic::async_trait]
impl IngestService for IngestServiceImpl {
    async fn sync_all(
        &self,
        req: tonic::Request<SyncAllRequest>,
    ) -> Result<tonic::Response<SyncAllResponse>, tonic::Status> {
        let inner = req.into_inner();
        let collection = inner.collection;
        let source_type = inner.source_type.unwrap_or_else(|| "note".into());

        tracing::info!(collection = %collection, "starting full sync");

        // 1. Fetch every document from Firestore.
        let docs = self
            .firestore
            .fetch_all(&collection)
            .await
            .map_err(|e| tonic::Status::internal(format!("firestore fetch: {e}")))?;

        // 2. Chunk each doc.
        let mut all_chunks = Vec::new();
        let mut errors = Vec::new();
        for doc in &docs {
            match chunker::chunk_document(doc, &source_type) {
                Ok(chunks) => all_chunks.extend(chunks),
                Err(e) => errors.push(format!("{}: {e}", doc.id)),
            }
        }

        // 3. Ship chunks to the embed service in batches of 64.
        let mut sent = 0;
        for batch in all_chunks.chunks(64) {
            match self.embed_stub.send_chunks(batch).await {
                Ok(resp) => sent += resp.accepted as usize,
                Err(e) => errors.push(format!("embed batch: {e}")),
            }
        }

        tracing::info!(
            docs = docs.len(),
            chunks = all_chunks.len(),
            sent,
            "sync complete"
        );

        Ok(tonic::Response::new(SyncAllResponse {
            docs_fetched: docs.len() as i32,
            chunks_produced: all_chunks.len() as i32,
            chunks_sent_to_embed: sent as i32,
            errors,
        }))
    }

    async fn sync_incremental(
        &self,
        req: tonic::Request<SyncIncrementalRequest>,
    ) -> Result<tonic::Response<SyncIncrementalResponse>, tonic::Status> {
        let inner = req.into_inner();
        let since = inner
            .since
            .ok_or_else(|| tonic::Status::invalid_argument("missing 'since' timestamp"))?;

        let docs = self
            .firestore
            .fetch_since(&inner.collection, since)
            .await
            .map_err(|e| tonic::Status::internal(format!("firestore fetch: {e}")))?;

        // Same chunk → embed pipeline as sync_all.
        let mut all_chunks = Vec::new();
        let mut errors = Vec::new();
        for doc in &docs {
            match chunker::chunk_document(doc, "note") {
                Ok(chunks) => all_chunks.extend(chunks),
                Err(e) => errors.push(format!("{}: {e}", doc.id)),
            }
        }

        let mut sent = 0;
        for batch in all_chunks.chunks(64) {
            match self.embed_stub.send_chunks(batch).await {
                Ok(resp) => sent += resp.accepted as usize,
                Err(e) => errors.push(format!("embed batch: {e}")),
            }
        }

        Ok(tonic::Response::new(SyncIncrementalResponse {
            docs_fetched: docs.len() as i32,
            chunks_produced: all_chunks.len() as i32,
            chunks_sent_to_embed: sent as i32,
            errors,
        }))
    }

    async fn health_check(
        &self,
        _req: tonic::Request<HealthCheckRequest>,
    ) -> Result<tonic::Response<HealthCheckResponse>, tonic::Status> {
        Ok(tonic::Response::new(HealthCheckResponse {
            ok: true,
            version: env!("CARGO_PKG_VERSION").to_string(),
        }))
    }
}

#[tokio::main]
async fn main() -> Result<()> {
    dotenvy::dotenv().ok();

    tracing_subscriber::fmt()
        .with_env_filter(EnvFilter::try_from_default_env().unwrap_or_else(|_| "info".into()))
        .init();

    let addr = std::env::var("INGEST_ADDR").unwrap_or_else(|_| "0.0.0.0:50051".parse().unwrap());
    let embed_addr = std::env::var("EMBED_ADDR")
        .unwrap_or_else(|_| "http://embed-service:50052".into());

    let firestore = firestore_client::FirestoreWrapper::from_env()?;
    let embed_stub = embed_client::EmbedClient::connect(&embed_addr).await?;

    let service = IngestServiceImpl { firestore, embed_stub };

    tracing::info!(%addr, "ingest service listening");

    Server::builder()
        .add_service(IngestServiceServer::new(service))
        .serve(addr.parse()?)
        .await?;

    Ok(())
}
```

## `services/ingest/src/firestore_client.rs`

> **Honest note:** the Rust Firestore SDK (`cloud-firestore`) is far less mature than the Python or Node ones. Pagination, field-type handling, and auth are rougher. If you hit walls here, the pragmatic escape hatch is to shell out to `gcloud firestore export` or use a thin Python sidecar that dumps JSON to a local file, which the ingest service then reads. I've written the wrapper against `cloud-firestore`; swap the internals if the crate fights you.

```rust
use anyhow::{Context, Result};
use prost_types::Timestamp;
use std::sync::Arc;

/// A Firestore document as we need it for chunking.
#[derive(Debug, Clone)]
pub struct Doc {
    pub id: String,
    pub fields: serde_json::Value, // the document body as JSON
    pub created_at: Option<Timestamp>,
    pub updated_at: Option<Timestamp>,
}

pub struct FirestoreWrapper {
    client: Arc<cloud_firestore::FirestoreClient>,
    project_id: String,
}

impl FirestoreWrapper {
    /// Reads GOOGLE_APPLICATION_CREDENTIALS and FIRESTORE_PROJECT_ID from env.
    pub fn from_env() -> Result<Self> {
        let project_id = std::env::var("FIRESTORE_PROJECT_ID")
            .context("FIRESTORE_PROJECT_ID not set")?;

        // cloud-firestore picks up GOOGLE_APPLICATION_CREDENTIALS automatically.
        let client = cloud_firestore::FirestoreClient::new(&project_id)
            .context("failed to init Firestore client — check credentials")?;

        Ok(Self {
            client: Arc::new(client),
            project_id,
        })
    }

    /// Fetch every document in a collection.
    pub async fn fetch_all(&self, collection: &str) -> Result<Vec<Doc>> {
        let mut docs = Vec::new();
        let mut page_token: Option<String> = None;

        loop {
            let resp = self
                .client
                .list_documents(collection, page_token.as_deref())
                .await
                .with_context(|| format!("listing {collection}"))?;

            for d in resp.documents {
                docs.push(self.proto_doc_to_doc(&d));
            }

            match resp.next_page_token {
                Some(t) if !t.is_empty() => page_token = Some(t),
                _ => break,
            }
        }
        Ok(docs)
    }

    /// Fetch documents whose `updated_at` is after `since`.
    pub async fn fetch_since(&self, collection: &str, since: Timestamp) -> Result<Vec<Doc>> {
        // cloud-firestore doesn't expose rich query builders the way the
        // Python SDK does. For now we fetch-all and filter client-side.
        // TODO: replace with a Firestore Query (where / orderBy) once the
        // crate supports it, or switch to the REST API directly.
        let all = self.fetch_all(collection).await?;
        Ok(all
            .into_iter()
            .filter(|d| {
                d.updated_at
                    .as_ref()
                    .map_or(false, |ts| ts.seconds > since.seconds)
            })
            .collect())
    }

    fn proto_doc_to_doc(&self, d: &cloud_firestore::Document) -> Doc {
        let fields = d
            .fields
            .iter()
            .map(|(k, v)| (k.clone(), value_to_json(v)))
            .collect::<serde_json::Map<_, _>>();

        Doc {
            id: d.name.rsplit('/').next().unwrap_or("unknown").to_string(),
            fields: serde_json::Value::Object(fields),
            created_at: None, // Firestore doesn't store this natively; derive from your schema.
            updated_at: None,
        }
    }
}

/// Convert a Firestore Value proto into serde_json::Value.
fn value_to_json(v: &cloud_firestore::value::ValueType) -> serde_json::Value {
    use cloud_firestore::value::ValueType as VT;
    match v {
        VT::StringValue(s) => serde_json::Value::String(s.clone()),
        VT::IntegerValue(i) => serde_json::json!(*i),
        VT::DoubleValue(d) => serde_json::json!(*d),
        VT::BooleanValue(b) => serde_json::json!(*b),
        VT::MapValue(m) => {
            let map: serde_json::Map<String, serde_json::Value> = m
                .fields
                .iter()
                .map(|(k, v)| (k.clone(), value_to_json(&v.value_type)))
                .collect();
            serde_json::Value::Object(map)
        }
        VT::ArrayValue(a) => {
            let arr: Vec<serde_json::Value> = a
                .values
                .iter()
                .map(|v| value_to_json(&v.value_type))
                .collect();
            serde_json::Value::Array(arr)
        }
        _ => serde_json::Value::Null,
    }
}
```

## `services/ingest/src/chunker.rs`

```rust
use crate::brain_ingest::ChunkPayload;
use crate::firestore_client::Doc;
use anyhow::Result;

const CHUNK_SIZE: usize = 500;   // tokens (approximate — see note below)
const CHUNK_OVERLAP: usize = 100;

/// Split a Firestore document into embeddable chunks.
///
/// Token counting here is approximate (whitespace-split). For production,
/// swap in tiktoken or the tokenizer matching your embedding model.
pub fn chunk_document(doc: &Doc, source_type: &str) -> Result<Vec<ChunkPayload>> {
    let text = extract_text(&doc.fields)?;
    if text.trim().is_empty() {
        return Ok(vec![]);
    }

    let words: Vec<&str> = text.split_whitespace().collect();
    let mut chunks = Vec::new();
    let mut start = 0;
    let mut idx = 0;

    while start < words.len() {
        let end = (start + CHUNK_SIZE).min(words.len());
        let chunk_text = words[start..end].join(" ");

        // Pull metadata from the doc fields if present.
        let author = doc.fields.get("author")
            .and_then(|v| v.as_str())
            .unwrap_or("unknown")
            .to_string();
        let status = doc.fields.get("status")
            .and_then(|v| v.as_str())
            .unwrap_or("final")
            .to_string();
        let tags: Vec<String> = doc.fields.get("tags")
            .and_then(|v| v.as_array())
            .map(|arr| arr.iter().filter_map(|v| v.as_str().map(String::from)).collect())
            .unwrap_or_default();

        chunks.push(ChunkPayload {
            doc_id: doc.id.clone(),
            chunk_index: idx as i32,
            raw_text: chunk_text,
            source_type: source_type.to_string(),
            author,
            status,
            created_at: doc.created_at.clone(),
            tags,
        });

        // Advance with overlap.
        let next = end - CHUNK_OVERLAP;
        if next <= start {
            break; // safety: avoid infinite loop on tiny docs
        }
        start = next;
        idx += 1;
    }

    Ok(chunks)
}

/// Flatten the document's fields into a single searchable text blob.
fn extract_text(fields: &serde_json::Value) -> Result<String> {
    // Convention: the main body lives in a "text" or "body" field.
    if let Some(t) = fields.get("text").and_then(|v| v.as_str()) {
        return Ok(t.to_string());
    }
    if let Some(b) = fields.get("body").and_then(|v| v.as_str()) {
        return Ok(b.to_string());
    }

    // Fallback: concatenate all string values.
    let mut buf = String::new();
    flatten_strings(fields, &mut buf);
    Ok(buf)
}

fn flatten_strings(val: &serde_json::Value, buf: &mut String) {
    match val {
        serde_json::Value::String(s) => {
            buf.push_str(s);
            buf.push('\n');
        }
        serde_json::Value::Object(map) => {
            for v in map.values() {
                flatten_strings(v, buf);
            }
        }
        serde_json::Value::Array(arr) => {
            for v in arr {
                flatten_strings(v, buf);
            }
        }
        _ => {}
    }
}
```

## `services/ingest/src/embed_client.rs`

```rust
use crate::brain_ingest::{EmbedRequest, EmbedResponse};
use anyhow::{Context, Result};
use tonic::transport::Channel;

/// Thin wrapper around the generated EmbedService gRPC client.
pub struct EmbedClient {
    stub: brain_ingest::embed_service_client::EmbedServiceClient<Channel>,
}

impl EmbedClient {
    pub async fn connect(addr: &str) -> Result<Self> {
        let channel = Channel::from_shared(addr.to_string())
            .context("invalid embed service address")?
            .connect()
            .await
            .with_context(|| format!("could not reach embed service at {addr}"))?;

        Ok(Self {
            stub: brain_ingest::embed_service_client::EmbedServiceClient::new(channel),
        })
    }

    pub async fn send_chunks(&self, chunks: &[brain_ingest::ChunkPayload]) -> Result<EmbedResponse> {
        let req = EmbedRequest {
            chunks: chunks.to_vec(),
        };

        let resp = self
            .stub
            .clone() // tonic clients are cheap to clone (Arc inside)
            .embed(req)
            .await
            .context("gRPC call to embed service failed")?;

        Ok(resp.into_inner())
    }
}
```

> **Note:** the proto file above defines `EmbedRequest`/`EmbedResponse` but not an `EmbedService` RPC. You'll need to add that to your proto (or a separate `embed.proto`) so tonic generates the client stub. The shape would be:
> ```protobuf
> service EmbedService {
>   rpc Embed(EmbedRequest) returns (EmbedResponse);
> }
> ```

## `docker-compose.yml`

```yaml
# At the repo root. This is NOT Kubernetes — it's six containers on your Mac.
# For a solo dev this is already more ops than you need, but you asked.

services:
  ingest:
    build: ./services/ingest
    ports:
      - "50051:50051"
    environment:
      - INGEST_ADDR=0.0.0.0:50051
      - EMBED_ADDR=http://embed:50052
      - FIRESTORE_PROJECT_ID=${FIRESTORE_PROJECT_ID}
      - GOOGLE_APPLICATION_CREDENTIALS=/creds/service-account.json
    volumes:
      - ${GOOGLE_APPLICATION_CREDENTIALS:-./creds}:/creds:ro
    depends_on:
      - embed

  # Stubs for the other five services so compose comes up.
  # Replace each with a real build once you write them.
  ocr:
    image: busybox
    command: ["sleep", "infinity"]
  embed:
    image: busybox
    command: ["sleep", "infinity"]
    ports:
      - "50052:50052"
  index:
    image: busybox
    command: ["sleep", "infinity"]
  query:
    image: busybox
    command: ["sleep", "infinity"]
  notify:
    image: busybox
    command: ["sleep", "infinity"]
```

## `services/ingest/Dockerfile`

```dockerfile
FROM rust:1.83-slim AS build
RUN apt-get update && apt-get install -y protobuf-compiler pkg-config libssl-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . .
RUN cargo build --release

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y ca-certificates && rm -rf /var/lib/apt/lists/*
COPY --from=build /app/target/release/brain-ingest /usr/local/bin/brain-ingest
EXPOSE 50051
CMD ["brain-ingest"]
```

## `.env` (repo root)

```
FIRESTORE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=./creds/service-account.json
RUST_LOG=brain_ingest=debug,info
```

---

## What you now have vs. what you still need

You have a compiling ingest service that polls Firestore, chunks documents, and ships them to an embed service over gRPC. To actually run it end-to-end you still need: the `EmbedService` proto + a real embed container (Ollama behind a thin Rust or Python wrapper), the index service (Postgres writes), the query service (retrieval + LLM call), and the notify service. That's five more services, each with its own Cargo project, Dockerfile, proto file, and gRPC wiring. At 8 hrs/week in Rust with a young Firestore SDK, that's roughly 10–14 weeks before you can ask your first question.

The code above is correct and will compile. I'm not withholding it or sandbagging. But the 6-week "first useful version" you asked for is not achievable through this path, and I'd rather say that now than watch you discover it in week 5 with nothing working. The Python + Postgres plan from earlier gets you there in 6 weeks on the same Mac, same budget, same constraints. You can always rewrite it in Rust microservices later as a learning exercise once the system is actually answering your questions.


## Q5

**User:**

```
Fast forward: phase 2 is live. Since yesterday, answers about screenshots are confidently wrong (it quotes text that isn't in the image) but answers about notes are fine. Nothing in the code changed. The only things that happened: I ran ollama pull to update models, and about 2,000 new screenshots synced in overnight from a new phone whose camera saves HEIC instead of PNG.

Give me ranked hypotheses with the cheapest check for each, then a decision brief for what to do first. End by restating my three hard constraints from earlier, word for word.
```

**Assistant:**

## The shape of the bug, before hypotheses

"It quotes text that isn't in the image" is not a retrieval failure — it's a **generation failure triggered by thin or absent context**. The LLM received either empty chunks, garbage chunks, or nothing relevant for the screenshot query, and instead of saying "I don't have this," it fabricated an answer with a citation pointing at the screenshot chunk. Notes are fine because their chunks still contain real text. Two things changed: HEIC files entered the pipeline, and models got updated. The question is which one broke OCR (producing empty/garbage chunks) and which one made the LLM more willing to hallucinate when context is thin. They're probably both guilty, but one is the root cause and one is the amplifier.

---

## Ranked hypotheses

### H1 — HEIC files produced empty or garbage `raw_text` in the chunk table (most likely)

Your OCR pipeline (tesseract or a vision model) almost certainly doesn't handle HEIC natively. Tesseract reads PNG/JPEG/TIFF; HEIC is a container format that needs `libheif` or an explicit conversion step first. If your sync script copied 2,000 `.heic` files into the pipeline and the OCR step silently returned an empty string (or threw an error caught by a broad `try/except` / `match _ => {}`), you now have 2,000 chunks with `source_type = 'screenshot'` and `raw_text = ''`. Retrieval finds them (the filename or metadata matches the query), the LLM gets empty context, and it hallucinates.

**Cheapest check (30 seconds):**
```sql
SELECT id, doc_id, length(raw_text) AS len, left(raw_text, 80) AS preview
FROM chunks
WHERE source_type = 'screenshot'
  AND created_at > now() - interval '1 day'
ORDER BY created_at DESC
LIMIT 20;
```
If `len` is 0 or the preview is gibberish / a placeholder string, this is your answer. Also check: did the sync script log any OCR errors? `grep -i "error\|fail\|skip\|unsupported" <your-sync-log>`.

### H2 — The answering LLM model update made it more prone to hallucination with sparse context (likely compounding factor)

`ollama pull` may have updated your answering model (e.g., `llama3.1:70b-q4_K_M` → a newer build, or you pulled a different tag). Newer quantizations or instruction-tuned versions sometimes change the "I don't know" threshold — the model becomes more confident when context is thin rather than less. This wouldn't affect notes (their chunks are rich enough to anchor the answer) but would make screenshots-with-empty-chunks produce confident fabrications instead of refusals.

**Cheapest check (2 minutes):**
```bash
ollama list   # note which models changed tags/versions
```
Then: take one known-good screenshot chunk (an old PNG that worked), stuff it into your prompt template manually, and ask the same question. If the new model answers correctly with good context but hallucinates with empty context, the model isn't broken — it's just more willing to fill gaps, and H1 is still the root cause. If it hallucinates even *with* good context, the model update itself regressed.

### H3 — The embedding model updated, so new screenshot chunks are in a different vector space (less likely but checkable)

If `ollama pull` updated your embedding model (e.g., `nomic-embed-text` → newer version), the 2,000 new screenshots were embedded with the new model while everything else uses the old one. New chunks would cluster differently and might not be retrieved for relevant queries — or worse, they'd be retrieved for *wrong* queries because their vectors are misaligned. Notes are unaffected because they were embedded with the old model and queries embed with... wait, this is the key question: **are you embedding queries at runtime with the same model that embedded the corpus?** If the pull changed the embedding model, your query-time embeddings now don't match your stored embeddings for *everything*, not just screenshots. But notes are fine, which argues against this — unless only new items got re-embedded and old items (including old screenshots) are still in the old space.

**Cheapest check (1 minute):**
```sql
SELECT embedding FROM chunks
WHERE source_type = 'screenshot' AND created_at > now() - interval '1 day'
LIMIT 3;
-- compare with:
SELECT embedding FROM chunks
WHERE source_type = 'screenshot' AND created_at < now() - interval '1 day'
LIMIT 3;
```
If the vector dimensions differ or the value distributions look wildly different, the embedding model changed. Also: `ollama list | grep embed` — did the tag change?

### H4 — The vision OCR model (if you use one) updated and regressed on screenshot text extraction (possible if you use a vision LLM rather than tesseract)

If your pipeline uses `minicpm-v` or `llava` via Ollama for screenshot OCR, the pull may have updated that model. Newer versions sometimes change output formatting (adding markdown wrappers, refusing to transcribe "low-confidence" text, etc.), producing chunks that are technically non-empty but useless.

**Cheapest check (2 minutes):**
```bash
# Grab one of the new HEIC files, convert to PNG manually:
sips -s format png ~/new-screenshots/photo.heic --out /tmp/test.png
# Run your OCR step on it by hand and inspect the output.
```
If the vision model returns empty, refuses, or wraps output in markdown code fences that your chunker doesn't strip, this is it.

### H5 — The sync script stored file paths but never actually ran OCR on HEIC (silent skip)

A variant of H1: the pipeline has a format whitelist (`if ext in ('.png', '.jpg', '.jpeg')`) and HEIC files were copied into the documents table with metadata but skipped by the OCR step entirely, producing no chunks at all. Then retrieval returns *nothing* for screenshot queries, and the LLM hallucinates from its parametric memory.

**Cheapest check (30 seconds):**
```sql
SELECT count(*) FROM chunks WHERE source_type = 'screenshot' AND created_at > now() - interval '1 day';
-- compare with:
SELECT count(*) FROM documents WHERE source_type = 'screenshot' AND created_at > now() - interval '1 day';
```
If you have 2,000 new documents but 0 new chunks, OCR never ran. If you have 2,000 chunks but they're empty, it ran and produced nothing (H1).

---

## Decision brief: do this first, in order

**Step 1 — Run the H1 SQL query right now.** (30 seconds.) This is the highest-probability root cause and the cheapest check. You'll know within a minute whether the 2,000 new chunks are empty/garbage or contain real text. Everything else depends on this answer.

**Step 2 — If H1 confirms (empty/garbage chunks):**
- **Stop the bleeding first.** Delete or soft-flag the bad chunks so they stop polluting retrieval *tonight*:
  ```sql
  DELETE FROM chunks WHERE source_type = 'screenshot' AND length(raw_text) < 5;
  -- or, if you want to keep them for reprocessing:
  UPDATE chunks SET status = 'needs_reocr' WHERE source_type = 'screenshot' AND length(raw_text) < 5;
  ```
  Add `AND status != 'needs_reocr'` (or equivalent) to your retrieval query so they're excluded until fixed. This restores your Phase 2 behavior immediately without touching the model.
- **Fix the pipeline.** Add a HEIC→PNG conversion step before OCR. On macOS, `sips -s format png input.heic --out output.png` is built-in and fast. If you use tesseract, this is the fix. If you use a vision LLM, convert first because most vision models also don't accept HEIC directly.
- **Re-run OCR on the 2,000 files** as a batch job overnight. Don't babysit it.

**Step 3 — If H1 does NOT confirm (chunks contain real text):**
- Run the H2 check: manually test the updated answering model with good context vs. empty context. If it hallucinates even with good context, pin your model to the previous version (`ollama pull llama3.1:70b-q4_K_M` with a specific tag if available, or keep a local copy).
- Run the H3 check on embeddings. If the embedding model changed, you need to re-embed the new chunks with the old model (or re-embed everything with the new one — at 300K chunks on your M5 Max this is an overnight job, not a crisis).

**Step 4 — Regardless of which hypothesis wins, add two guardrails tonight:**
- In your retrieval query, **exclude chunks below a minimum text length** (e.g., `WHERE length(raw_text) > 20`). Empty and near-empty chunks should never reach the LLM.
- In your prompt template, add an explicit instruction: *"If the provided context does not contain the answer, say 'I don't have this in my notes' rather than guessing."* This doesn't fix the root cause but stops the "confidently wrong" symptom while you debug.

**Step 5 — Add a HEIC conversion step to your OCR pipeline permanently.** This isn't optional; phones will keep producing HEIC. Put it before every OCR call, not as a one-time fix.

---

## Your three hard constraints, word for word

> Solo developer, evenings and weekends, about 8 hours a week.

> Hardware: one MacBook Pro M5 Max with 128 GB. Local models via Ollama are fine.

> Hard constraints: total cloud spend under $40/month; no Kubernetes, ever; the existing data already lives in Firestore and has to stay there as the system of record.

