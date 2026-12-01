# Transcript B

## Q1

**User:**

```
I want to build something that turns all my scattered stuff (notes, screenshots, chat exports, half-finished docs) into a personal brain I can actually ask questions of, and that notices things for me. Big vision: it should feel like a chief of staff, not a search box. Where do we even start?
```

**Assistant:**

# Building Your Chief of Staff (Not a Search Box)

The distinction you drew is the whole game. A search box waits for you to know what to ask. A chief of staff *already knows what you need* and says "hey, did you mean to follow up on that?" or "this thing you wrote in March contradicts what you said last week." So the architecture has to be built around **proactive reasoning over your context**, not just retrieval.

Here's a path that gets you to "wow" fast while building toward the full vision.

---

## Phase 0: Pick Your First 100 Items (this week)

Don't build the ingestion pipeline for everything yet. Pick the *one* source that hurts most right now — probably your notes app or a folder of half-finished docs. Get those into a single, queryable place. The goal is to have a small corpus you can interrogate and feel the difference between "grep" and "understanding."

Concretely: dump them into a flat directory or a simple database (SQLite is fine). Write down 10 questions you *wish* you could ask that corpus. That list is your spec.

---

## Phase 1: The Good Search Box (Week 1–2)

This is the foundation, and it's where most people over-engineer. You need:

**Ingestion → Chunking → Embedding → Retrieval**

- **Ingest:** A script (or small service) that reads your chosen source, normalizes format (markdown, plain text, extracted text from PDFs/screenshots via an OCR/vision model), and stores each chunk with metadata: `source_file`, `date_created`, `last_modified`, `project/tag` (even if you just guess tags), `status` (draft / done / abandoned).
- **Chunking:** Don't blindly split at 512 tokens. Respect document structure — headings, paragraphs, list items. A half-finished doc should stay *one* chunk if it's under ~800 tokens so the model sees the whole thought.
- **Embedding + vector store:** Use a good embedding model (Cohere `embed-v3`, OpenAI `text-embedding-3-large`, or local `nomic-embed` if you want zero API cost). Store in something with hybrid search: **Qdrant**, **Weaviate**, or even **pgvector** if you want to keep it in one database. Hybrid = vector similarity + keyword (BM25) so "that thing about the Q3 budget" works *and* "the meeting notes from March 14th" works.
- **Retrieval → LLM:** Retrieve top-k chunks, stuff them into a system prompt that says *"You are answering questions about this person's personal knowledge base. Cite which file/section you're drawing from. If the answer isn't here, say so."* Use a model with good instruction-following (Claude, GPT-4o, or a local Llama 3 / Mistral if privacy matters).

**The "not a search box" detail that's easy to add now:** after retrieval, have the LLM do a second pass: *"Given these retrieved chunks, is there anything the user didn't ask about but probably should know? Is there a contradiction? A commitment they made? A next step implied?"* This single prompt addition starts the chief-of-staff feeling.

---

## Phase 2: Memory and Connection (Week 3–5)

This is where it stops being a Q&A bot and starts being *yours*.

**Structured memory layer alongside the vector store:**
- **Entities:** People, projects, dates, commitments, decisions. When you ingest or when the LLM processes a conversation, extract these into a simple table: `entity_type | name | attributes | related_entities | first_seen | last_mentioned`.
- **Commitments & follow-ups:** "I'll send the deck by Friday," "need to call Sarah about the contract," "decided to go with Postgres." These are gold. Store them with a `due_date` (if inferable) and `status`.
- **Relationships:** "This screenshot is from the same project as that doc." Even coarse tagging ("work / personal / project-X") creates a graph you can traverse.

**Cross-referencing on query:** When the user asks "what's the status of the vendor thing?", retrieve not just text chunks but also the entity row, its related entities, any open commitments, and the most recent mention. Assemble a *briefing*, not a search result.

**The "I noticed" feature (early version):** A nightly (or on-ingest) job that:
- Flags contradictions ("In doc A you said X, in chat export B you said not-X")
- Surfaces stale commitments ("You said you'd follow up with Dana 3 weeks ago — still open?")
- Connects new items to old ones ("This screenshot looks related to the half-finished architecture doc from February")

Even a simple LLM prompt over pairs of chunks ("do these relate? do they contradict?") run on a schedule gets you 80% of the magic.

---

## Phase 3: Proactive Chief of Staff (Week 6–10)

Now it *talks to you* without being asked.

- **Morning brief:** A scheduled job that assembles "Here's what's open, what's due this week, what you've been circling but not finishing, and one connection I noticed." Delivered via whatever channel you prefer (email, Slack, a simple web dashboard, a terminal app).
- **Ingestion triggers:** When a new file lands or a chat export updates, the system re-runs its "notices" pass and pings you *if* something is actionable. Not a firehose — a filter. "Worth your attention: yes/no + one sentence why."
- **Draft completion:** You have a half-finished doc. The system says: "You stopped at the pricing section. Based on your other notes, here's what you'd probably write next. Want me to draft it?"
- **Decision journaling:** When you make a call ("we're going with X"), it tags it, and three months later surfaces: "You chose X in March because of Y. Is that still holding?"

The key design principle: **the system should have an opinion about what matters, but always be one "no" away from silence.** A chief of staff who interrupts 40 times a day is a liability.

---

## Phase 4: Multi-Source, Multi-Modal (Ongoing)

Once the core loop works on one source, you add others with the same pipeline:

| Source | Ingestion approach |
|---|---|
| Notes (Obsidian, Notion, Apple Notes) | API or file sync → markdown → chunk |
| Screenshots / images | Vision model (GPT-4o, Claude) → extract text + describe context → store as text with image ref |
| Chat exports (Slack, iMessage, email) | Parse to structured messages → group by thread/topic → chunk by conversation |
| Half-finished docs | Same as notes, but tag `status: draft` and feed into the "completion" feature |
| Calendar / tasks | Structured ingestion directly into the entity/commitment layer |

Each source just needs an adapter that outputs: `{text, metadata, date, source_type}`. The rest of the pipeline is shared.

---

## Stack I'd Actually Pick (opinionated)

- **Orchestration:** A small Python service (FastAPI) or a Node app. You don't need LangChain. You need ~200 lines of glue: ingest → embed → store → retrieve → prompt → respond.
- **Vector + structured storage:** **Qdrant** (vectors) + **SQLite or Postgres** (entities, commitments, metadata). Or just **pgvector** if you want one database. Keep it boring.
- **LLM:** Claude or GPT-4o for the reasoning layer. A smaller/faster model for the nightly "notices" batch job to control cost.
- **Interface to start:** A simple chat UI (Streamlit, Gradio, or even a terminal REPL) + a daily email digest. Add a proper dashboard later.
- **Proactivity engine:** Cron jobs / a simple task queue (Celery, or just `schedule` in Python). The "notices" job is the whole engine at first.

---

## The One Thing That'll Make or Break It

**The quality of your chunking and metadata.** If you dump a 20-page doc into 512-token chunks with no context about what section it's in, who it's for, or whether it's a draft — no amount of fancy retrieval will save you. Spend real time on:

- Preserving document structure in your chunks (include the heading path: `Project X > Pricing > Rationale`)
- Tagging status and intent at ingest time (even with an LLM pass that says "is this a decision, a question, a draft, a reference?")
- Keeping provenance so you can always say "this came from your Slack message on March 12th, in the #engineering channel"

A chief of staff who cites sources and knows *where* something came from is trustworthy. One that hallucinates a connection between two unrelated notes loses your trust in one day.

---

## Where to Start *Today*

1. Pick your single most painful source. Export it.
2. Write the 10 questions list.
3. Build the ingest → embed → retrieve → answer loop on that one source. Even a script, not a service.
4. Add the "did I notice anything else?" second-pass prompt.
5. Ask yourself your 10 questions. Feel the gap between "here are 5 relevant paragraphs" and "here's what I think you actually need to know."

That gap *is* the product. Everything in Phases 2–4 is closing that gap systematically.

You don't need a perfect architecture on day one. You need a loop that's good enough to feel the difference, and then you iterate toward proactivity. The chief-of-staff feeling isn't one feature — it's the *accumulation* of small "I noticed this for you" moments over weeks.

What's your most painful source right now? I can get more specific on the ingestion and chunking strategy for it.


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

# Architecture Options for Your Personal Brain

## First: The pgvector Claim

Your friend isn't wrong that pgvector is a solid choice. But "always faster than anything else" is a myth, and it's a misleading frame at your scale. Let me show you why, because it changes the decision.

You have ~42K vectors (30K notes + 12K screenshots), growing ~50/day. That's roughly **60K vectors in a year**. A single vector at 1024 dimensions is 4 KB. Your entire vector corpus is **~250 MB**. On your M5 Max, brute-force cosine similarity over 60K × 1024 floats in numpy takes **~1–2 milliseconds**. pgvector with an HNSW index gets you to ~0.3 ms. Qdrant local gets you to ~0.2 ms. You are optimizing the last 0.5 ms of a pipeline where your LLM inference step takes 2–8 seconds. The vector store is not your bottleneck. It won't be for another two years.

The real question isn't "which vector index is fastest." It's: **given that Firestore is your system of record and you have 48 hours of dev time, which architecture minimizes the sync surface you have to build and maintain?**

That's where pgvector starts to cost you.

---

## Option A: Firestore + Local Vector Index (Chroma or Qdrant) + SQLite + Local LLM

**The shape:**

```
┌─────────────────────────────────────────────────────────┐
│  YOUR MAC (M5 Max, 128 GB)                              │
│                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌───────────┐  │
│  │ Ingestion    │    │ Vector store │    │ SQLite    │  │
│  │ service      │───▶│ (Chroma or  │    │ (entities,│  │
│  │ (Python)     │    │  Qdrant)    │    │ commits,  │  │
│  │              │    │ ~250 MB     │    │ relations)│  │
│  └──────┬───────┘    └──────────────┘    └───────────┘  │
│         │                                               │
│  ┌──────▼───────┐    ┌──────────────────────────────┐   │
│  │ Ollama       │    │ Proactive jobs (cron)        │   │
│  │ - embed model│    │ - nightly "notices" scan     │   │
│  │ - LLM (32B+) │    │ - contradiction check        │   │
│  └──────────────┘    │ - stale commitment flag      │   │
│                      └──────────────────────────────┘   │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Interface: Streamlit / FastAPI + simple web UI   │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
         ▲
         │  read/write (system of record)
         │
┌────────┴────────┐
│  Firestore      │  ← your 30K notes, 12K screenshots,
│  (cloud)        │     metadata. Nothing moves out.
└─────────────────┘
```

**How it works:**

- A Python service on your Mac polls (or uses a Cloud Function trigger that writes to a small "new items" collection in Firestore) for new/updated docs. It reads them, chunks them respecting structure, embeds with a local model (`nomic-embed-text` or `mxbai-embed-large` via Ollama), and upserts into the local vector store.
- The vector store holds: embedding vector + chunk text + metadata (source doc ID in Firestore, heading path, date, status, tags). It does **not** hold your full documents. It holds enough to retrieve and rank.
- SQLite holds your structured layer: entities, commitments, relationships, the "is this a decision or a draft?" classification. One file. No server.
- When you ask a question: query the vector store → get top-k chunk IDs → fetch full context from Firestore (or use the chunk text if it's self-contained) → stuff into your local LLM with a system prompt → get an answer with citations.
- Proactive jobs run on a schedule (cron, or a simple `schedule` library in Python). They scan recent chunks, check for contradictions, flag stale commitments, surface connections. Results go into SQLite and optionally into a "briefing" collection in Firestore that your UI reads.

**Cloud spend:** Firestore only. At 42K docs, ~50 new/day, and maybe 200–500 reads/day (ingestion sync + your queries), you're looking at **$3–8/month**. Well under budget. No LLM API costs because Ollama is local.

**Tradeoffs:**
- ✅ Zero sync *to* a second database. Firestore stays the single source of truth for content. The vector store and SQLite are **derived, disposable indexes**. If you delete them, you rebuild from Firestore in an hour. You never have to reconcile two systems of record.
- ✅ ChromaDB is a Python library that stores everything in a local directory. No server process. `import chromadb; db = chromadb.PersistentClient(path="./vectors")`. That's it. Qdrant in Docker is also fine and more robust if you want to grow, but at 60K vectors you don't need it yet.
- ✅ Your 128 GB of unified memory means you can run a **32B–70B parameter LLM locally** (Qwen2.5-32B or Llama 3.1 70B Q4) for the reasoning layer, and a good embedding model alongside it. No cloud inference cost, no rate limits, no privacy concerns.
- ✅ Total moving parts: one Python process (ingestion), one Python process (API/UI), Ollama, optionally one Docker container (Qdrant). No Kubernetes. No Postgres. No ETL pipeline.
- ⚠️ ChromaDB is not as battle-tested as Qdrant for concurrent writes. At your volume (50 new items/day) this is a non-issue. If you ever hit 10K+ items/day, swap to Qdrant. The interface is nearly identical.
- ⚠️ You're running everything on one machine. If your Mac sleeps, proactive jobs don't run. Mitigation: use `caffeinate` or schedule jobs for when you're active. For a personal tool, this is fine.
- ⚠️ No transactional consistency between the vector store and SQLite. But you don't need it — they're both derived from Firestore. If one gets stale, you re-run ingestion.

**6-week build estimate (48 hrs):**
| Week | Work | Hours |
|---|---|---|
| 1 | Ingestion pipeline: Firestore reader → chunker → embedder → Chroma upsert. Handle the 30K backfill. | 12 |
| 2 | Retrieval + LLM answer loop. Citation formatting. The "did I notice anything else?" second pass. | 10 |
| 3 | Entity/commitment extraction into SQLite. Cross-reference on query. | 10 |
| 4 | Proactive jobs: contradiction scan, stale commitments, connection surfacing. Briefing generation. | 8 |
| 5 | UI (Streamlit is fine for v1). Screenshot ingestion via local vision model. Polish. | 6 |
| 6 | Buffer: edge cases, backfill fixes, "it feels like a chief of staff" tuning. | 2 |

---

## Option B: Firestore + Postgres/pgvector (the friend's architecture)

**The shape:**

```
Firestore (system of record)
    │
    │  ETL sync job (you build and maintain this)
    ▼
Postgres + pgvector
  - notes table (full text, mirrored from Firestore)
  - chunks table (chunked text + embedding vector)
  - entities, commitments, relations tables
  - hybrid search: vector + full-text in one query
```

**The honest tradeoff analysis:**

- ✅ **One database for everything.** Vector search, structured queries, full-text search, all transactional. If you want to do `SELECT * FROM commitments WHERE due_date < now() AND related_entity IN (SELECT id FROM entities WHERE name = 'Dana')` in the same query as a vector similarity join, pgvector makes that one SQL statement. That's genuinely elegant.
- ✅ **Hybrid search in one engine.** BM25 + vector in a single `ORDER BY` with a weighted score. No need to merge two result sets.
- ✅ **Mature tooling.** psql, migrations, backup, all the things you know.
- ⚠️ **You now own an ETL pipeline.** Every new note in Firestore must propagate to Postgres. Every update. Every deletion. You need to handle: ordering (Firestore writes aren't globally ordered), partial updates, conflict resolution, backfill of 42K docs, and the ongoing 50/day trickle. This is **10–15 hours of your 48-hour budget** before you've written a single line of retrieval logic. And it's not a one-time cost — every schema change to your Firestore data model means updating the sync job.
- ⚠️ **Two systems of record in practice.** You said Firestore *has* to stay the system of record. But if Postgres is where you query, where you store embeddings, where you store entities and commitments, it *becomes* the operational system of record. And now you have to answer: "If Postgres and Firestore disagree, which one wins?" That's a design question that eats hours in meetings-with-yourself at 11 PM.
- ⚠️ **Hosting.** You can run Postgres locally (fine, no cost), but then you're running two local services (Postgres + Ollama) plus your app. Or you put Postgres on a cloud VM ($10–20/month for a small instance), which eats 25–50% of your budget and adds a network hop to every query.
- ⚠️ **The "faster" advantage is invisible at your scale.** As I noted, you're in the sub-millisecond range either way. You'd be paying real engineering complexity for a performance gain you can't measure.

**6-week build estimate (48 hrs):**
| Week | Work | Hours |
|---|---|---|
| 1 | Firestore → Postgres ETL. Schema design. Backfill 42K docs. Handle updates/deletes. | 15 |
| 2 | Chunking + embedding pipeline writing to pgvector. Hybrid search setup. | 10 |
| 3 | Retrieval + LLM answer loop. Entity/commitment layer in Postgres. | 10 |
| 4 | Proactive jobs. Briefing generation. | 8 |
| 5 | UI, screenshots, polish. | 5 |
| 6 | Buffer. (You'll need it for ETL edge cases.) | 0 |

That's 48 hours with **zero buffer**. And the ETL is a permanent maintenance tax on every future change.

---

## Option C: Firestore + Local FAISS/numpy + SQLite (the "boring" option)

**The shape:** Same as Option A, but replace Chroma/Qdrant with a plain numpy array loaded into memory and a brute-force dot product.

- 60K × 1024 float32 = **~250 MB**. Your M5 Max has 128 GB of RAM. This fits in L2 cache territory. Brute-force search is **~1 ms**.
- No vector DB at all. A numpy file on disk, loaded into memory at startup. `np.dot(queries, vectors.T)` and you have your top-k.
- SQLite for structured data, same as Option A.

**Tradeoffs:**
- ✅ Absolute minimum moving parts. No Chroma, no Qdrant, no Docker. Two Python files and a numpy array.
- ✅ Zero "vector database" to configure, upgrade, or debug.
- ⚠️ No persistence of vector metadata in a queryable way. You need SQLite to store the chunk→doc mapping, heading paths, tags. The numpy file is just the vectors; all context lives in SQLite. This works, but it's slightly less ergonomic than Chroma where vectors + metadata live together.
- ⚠️ No incremental updates without rewriting the numpy array. At 50 new items/day this means a nightly re-embed of new chunks and an append to the array. Fine, but you're hand-rolling what Chroma gives you for free.
- ⚠️ If you ever want to do filtered vector search ("only search within project X"), you're doing it in Python after the dot product, not in the DB. At 60K vectors this is still fast, but it's more code.

This is a valid choice if you want maximum simplicity and don't care about the ergonomic metadata handling. But for 6 weeks of dev time, the extra ~3 hours Chroma saves you in plumbing is better spent on the "chief of staff" features.

---

## My Recommendation: Option A

**Firestore stays the system of record. Everything else is a local, disposable, derived index.**

Here's why this wins for *your* constraints specifically:

1. **The sync problem disappears.** You don't build an ETL pipeline. You build a one-directional reader: Firestore → local index. If the local index breaks, you delete it and re-run. There's no "which database is correct?" question because there's only one source of truth. This saves you 10–15 hours in week 1 and a permanent maintenance tax forever after.

2. **Your hardware is the feature.** 128 GB unified memory on M5 Max means you can run a 70B-parameter LLM locally with room to spare. That's your reasoning engine, your entity extractor, your contradiction detector, your "draft completion" drafter — all local, all free, all private. A cloud LLM API at $40/month would give you rate-limited access to something comparable. Your Mac gives you unlimited calls.

3. **The vector store is a non-issue at your scale.** 60K vectors is *small*. ChromaDB handles it with zero configuration. You will not outgrow it for years. When you do (unlikely), you swap to Qdrant and change ~10 lines of code. The friend's pgvector "speed" advantage is a rounding error in your pipeline.

4. **48 hours is enough.** Option A's build plan has 2 hours of buffer. Option B's has zero and a permanent ETL tax. For a solo dev with evenings-and-weekends energy, the option that lets you spend week 4 building "I noticed you haven't followed up with Dana" instead of debugging a Firestore→Postgres sync conflict is the right one.

5. **The $40 budget is trivially met.** Firestore at your volume is ~$5/month. Everything else runs on your Mac. You have $35 of headroom for... nothing. You don't need anything. That's the point.

### The one thing I'd do differently from the generic advice

Don't build a "search box" and then add proactivity. Build the **proactive scan** in week 1 alongside the ingestion pipeline, even if it's crude. Here's why: the nightly job that says *"these two notes contradict each other"* or *"you said you'd do X three weeks ago"* is the feature that makes this feel like a chief of staff instead of a search box. It's also the easiest to build early because it just needs your chunks and an LLM prompt. If you defer it to week 4, you'll spend weeks 1–3 building a better search box, which is the wrong product.

The search box is table stakes. The "I noticed this for you" is the product. Build both in parallel from day one.

### Concrete first step (this weekend, ~4 hours)

```
1. Write a Python script that:
   - Reads all 30K notes from Firestore (batch read, ~5 min)
   - Chunks them by heading/paragraph structure
   - Embeds with nomic-embed-text via Ollama (~20 min on M5 Max)
   - Stores in ChromaDB at ~/brain/vectors/
   - Prints: "Done. 30,000 notes → 47,213 chunks. Ready."

2. Write a second script that:
   - Takes a question from stdin
   - Queries ChromaDB for top-5 chunks
   - Sends them to Qwen2.5-32B via Ollama with the prompt:
     "Answer using only this context. Cite which note you're quoting.
      Then say: 'Also worth noting:' and list anything in these
      chunks the user didn't ask about but probably should know."
   - Prints the answer

3. Ask yourself 5 questions from your actual notes.
   Feel the difference between "here are 5 paragraphs" and
   "here's what I think you need, and here's a thing you forgot."

That's your v0. It takes a weekend. Everything else is iteration on that loop.
```

You'll have a working, useful tool in 4 hours. The remaining 6 weeks are making it *proactive*, *connected*, and *yours*. And none of that requires Postgres, Kubernetes, or more than $5/month in the cloud.


## Q3

**User:**

```
Go with your recommendation. Give me the build plan in exactly 4 phases. For each phase: goal, what gets built, the main risk, and how I verify it's done. Fit it into the 6 weeks.
```

**Assistant:**

# Build Plan: Your Personal Brain in 6 Weeks

**Stack locked in:** Python 3.12, ChromaDB (PersistentClient), SQLite (single file at `~/brain/memory.db`), Ollama (`nomic-embed-text` for embeddings, `qwen2.5:32b` for reasoning), Streamlit for UI, `schedule` library for proactive jobs. One repo. One `requirements.txt`. No Docker needed.

**Total budget:** 48 hours. I've allocated 42 to build, 6 to buffer.

---

## Phase 1 — The Loop That Works
**Weeks 1–2 · ~14 hours**

### Goal
You can ask a question in a terminal and get a cited answer drawn from your 30K notes. The "also worth noting" second pass fires. This is the minimum viable brain.

### What gets built

**`ingest.py`** (one script, ~150 lines)
- Connects to Firestore via `google-cloud-firestore`. Batch-reads all docs from your notes collection in pages of 400 (Firestore's max). For each doc: extract text, split into chunks at heading boundaries (lines starting with `#`, `##`, or blank-line-separated paragraphs > 800 chars get split). Each chunk gets metadata: `{doc_id, heading_path, date_modified, status}`.
- Calls Ollama `/api/embed` with `nomic-embed-text` for each chunk. Batches of 64 to keep memory flat. On M5 Max this is ~15–20 min for the full 30K backfill.
- Upserts into ChromaDB at `~/brain/vectors/`. Chroma's `PersistentClient` means it survives restarts, no server process.
- Idempotent: re-running it upserts by `doc_id + chunk_index`, so you never get duplicates. Deletions in Firestore are handled by a nightly diff (Phase 3), not here.
- Prints a summary: `"Backfill complete. 30,000 docs → 47,213 chunks. Elapsed: 18m 42s."`

**`query.py`** (one script, ~100 lines)
- Reads a question from `sys.argv` or stdin.
- Embeds the question with the same model. Queries ChromaDB for top-7 chunks (not 5 — you want context margin).
- Assembles a prompt:

```
You are answering a question about this person's personal notes.
Use ONLY the provided context. Cite each claim as [Note: {heading_path}, {date}].
If the answer isn't in the context, say "I don't have that in your notes."

After your answer, add a section:
"Also worth noting:"
- List anything in these chunks the user didn't ask about but probably should know.
- Flag any contradiction between chunks.
- Flag any commitment or next step implied.
If there's nothing to flag, write "Nothing else stands out."

Context:
{chunk_1}
{chunk_2}
...
```

- Sends to Ollama `/api/chat` with `qwen2.5:32b`. Prints the response.

**`streamlit_app.py`** (one file, ~60 lines)
- A text box for questions, a "Run" button, renders the answer in markdown. This is your UI for weeks 1–4. Don't overbuild it.

### Main risk
**Your notes are structurally inconsistent.** Some are clean markdown with headings. Some are wall-of-text blobs. Some have nested lists that break naive paragraph splitting. If your chunker produces 47K chunks where 30% of them are orphaned list items with no heading context, your retrieval quality tanks and the LLM can't cite properly.

**Mitigation:** Before you run the full backfill, run the chunker on a random sample of 200 notes. Print the chunks. Read them. If more than ~15% look like garbage (orphaned bullets, truncated sentences, no heading path), adjust the splitter *before* you embed 30K docs. This is a 2-hour investment that saves a 4-hour re-embed.

### How you verify it's done
1. Run `python ingest.py`. It completes without errors. `ls ~/brain/vectors/` shows a non-empty directory.
2. Run `python query.py "what did I decide about the pricing model last quarter?"` You get an answer that cites at least one note by heading path and date. The "Also worth noting" section is present (even if it says "Nothing else stands out").
3. Ask 5 questions from your actual notes. At least 4 of 5 give you a correct, cited answer. If 2 or fewer are right, the chunking or retrieval is broken — fix before moving on.
4. Kill the terminal. Re-run `query.py`. It still works (ChromaDB persisted).

---

## Phase 2 — The Memory Layer
**Week 3 · ~10 hours**

### Goal
The system knows *who, what, when, and what's owed*. When you ask "what's the status of the vendor thing?", it doesn't just pull text chunks. It pulls the entity, the open commitments tied to it, the last decision made, and the most recent mention. This is where it stops being a search box.

### What gets built

**`memory.py`** (the SQLite layer, ~120 lines)
- Schema in `~/brain/memory.db`:

```sql
CREATE TABLE entities (
  id INTEGER PRIMARY KEY,
  type TEXT NOT NULL,          -- 'person' | 'project' | 'decision' | 'commitment'
  name TEXT NOT NULL,
  attributes TEXT,             -- JSON blob: {"role": "vendor", "context": "Q3 contract"}
  first_seen TEXT,
  last_mentioned TEXT,
  related_entity_ids TEXT      -- JSON array of entity IDs
);

CREATE TABLE commitments (
  id INTEGER PRIMARY KEY,
  entity_id INTEGER REFERENCES entities(id),
  description TEXT NOT NULL,
  due_date TEXT,               -- ISO date or NULL
  status TEXT DEFAULT 'open',  -- 'open' | 'done' | 'dropped'
  source_doc_id TEXT,          -- Firestore doc ID it came from
  created_at TEXT
);

CREATE TABLE notes_index (
  doc_id TEXT PRIMARY KEY,     -- Firestore doc ID
  entity_ids TEXT,             -- JSON array of entity IDs this note touches
  status TEXT,                 -- 'draft' | 'final' | 'abandoned' | 'reference'
  last_ingested TEXT
);
```

- A function `extract_entities(chunks: list[dict]) -> list[dict]` that sends a batch of chunks to `qwen2.5:32b` with the prompt: *"Extract all people, projects, decisions, and commitments from these notes. Return JSON. For each commitment, infer a due date if one is stated or implied."*
- Run this during ingestion (Phase 1's script gets a second pass) and on every new item. Results upsert into SQLite.

**`retrieve.py`** (replaces the naive top-k in Phase 1, ~80 lines)
- When a query comes in:
  1. Embed it, get top-7 chunks from ChromaDB (same as before).
  2. Also query SQLite: `SELECT * FROM entities WHERE name LIKE ?` and `SELECT * FROM commitments WHERE status = 'open' AND entity_id IN (...)`.
  3. Assemble a **briefing prompt** instead of a raw context dump:

```
You are the user's chief of staff. Here is what I found:

## Directly relevant notes:
{top_chunks_with_citations}

## Related open commitments:
- "Send revised contract to Dana" — due 2025-01-15, status: open (from note X)
- "Follow up on pricing feedback" — no due date, status: open (from note Y)

## Decisions made:
- "Going with Postgres over MongoDB" — 2024-11-03 (from note Z)

Answer the user's question using all of the above. Be direct. If a commitment is stale (>2 weeks past due), flag it.
```

- This is the single biggest UX jump. The answer now says *"You said you'd send that to Dana on January 15th — that's been open for 3 weeks. Want me to draft the email?"* instead of just quoting a paragraph.

### Main risk
**Entity extraction noise.** A 32B local model will hallucinate entities. "The vendor thing" becomes an entity named `vendor_thing` with no useful attributes. Two mentions of "Dana" in different contexts become two entities. You'll spend an evening cleaning up a SQLite table full of junk.

**Mitigation:** Don't try to be clever. Use a strict JSON schema in the prompt. Require the model to quote the exact text span that triggered the extraction (`"evidence": "I'll send the deck to Dana by Friday"`). If it can't cite a span, discard it. Run extraction on 50 notes first, eyeball the output, tighten the prompt, *then* run the full 30K backfill. Budget 2 hours for this tuning pass.

### How you verify it's done
1. `sqlite3 ~/brain/memory.db "SELECT type, COUNT(*) FROM entities GROUP BY type;"` returns sensible numbers. You have maybe 50–200 people/projects, not 4,000.
2. Ask: *"What do I still owe Dana?"* The answer includes the specific commitment, its due date, and how long it's been open. It cites the source note.
3. Ask: *"What did I decide about the database?"* The answer references the decision entity, the date, and the rationale from the note. It does *not* just quote a paragraph about databases in general.
4. Ask a question that has no related entities (e.g., "what's a good restaurant in Lisbon?"). The system says "I don't have that in your notes" and doesn't hallucinate an entity.

---

## Phase 3 — The Chief of Staff Wakes Up
**Week 4 · ~10 hours**

### Goal
The system talks to you without being asked. Every morning (or every time you open the app), it has a briefing: what's stale, what contradicts, what connects. This is the feature your friend will say "wait, it *noticed* that?" about.

### What gets built

**`proactive.py`** (the nightly scan, ~150 lines)
- Runs via `schedule` library (or a cron job: `0 7 * * * python ~/brain/proactive.py`). Three passes:

**Pass 1 — Stale commitments.**
```sql
SELECT c.*, e.name FROM commitments c
JOIN entities e ON c.entity_id = e.id
WHERE c.status = 'open'
  AND (c.due_date < date('now', '-7 days') OR c.created_at < date('now', '-21 days'))
ORDER BY c.due_date ASC;
```
For each hit, send to the LLM: *"This commitment is {N} days old. Based on the source note and any related notes, is this likely still relevant or has it been superseded? Suggest a one-line nudge."* Write results to a `briefings` table in SQLite.

**Pass 2 — Contradiction scan.**
- Pull all chunks modified in the last 7 days. For each new chunk, find the top-3 most similar *existing* chunks (vector search). Send pairs to the LLM: *"Do these two notes contradict each other? If yes, quote the specific conflicting claims. If no, say 'consistent'."*
- Only flag if the model says "contradiction" AND quotes both sides. This keeps false positives low. At 50 new items/day, this is ~150 pair-checks per night. On M5 Max with a 32B model, that's ~10–15 minutes of compute. Fine.

**Pass 3 — Connection surfacing.**
- For each new chunk, find top-5 similar chunks from *different* source docs. LLM prompt: *"These two notes are from different documents. Is there a meaningful connection? A shared project, a person, a theme? If yes, describe the link in one sentence. If no, say 'unrelated'."*
- Store positive links as `related_entity_ids` updates in SQLite.

**`briefing.py`** (the morning digest, ~60 lines)
- Reads the `briefings` table for today. Assembles a plain-text or markdown summary:

```
MORNING BRIEF — Tuesday, Jan 28

⚠️  Stale: "Send revised contract to Dana" has been open 19 days (due Jan 15).
    Source: [Note: Q3 Vendors / Contract Draft, Nov 3]
    Suggested nudge: "Dana, circling back on the revised contract — want me to send it today?"

🔀  Possible contradiction:
    In [Pricing Strategy, Dec 10] you wrote "we're going with tiered pricing."
    In [Board Prep Notes, Jan 20] you wrote "flat rate for year one."
    Which is current?

🔗  Connection noticed:
    Your screenshot from Jan 25 (dashboard mockup) references the same
    metric as your half-finished doc "Analytics Spec" (Dec 2).
    The spec doesn't mention the new filter you added in the screenshot.
```

- This gets printed to the Streamlit app on load, and optionally written to a `briefings` collection in Firestore so you can read it from your phone later.

### Main risk
**Noise.** The contradiction scan flags "I like Python" vs. "I prefer Rust" as a contradiction. The connection surfacer links two notes about "performance" that have nothing to do with each other. After three days of 12 false positives per morning, you stop reading the briefing and the feature dies.

**Mitigation:** Be aggressive in filtering. Require the LLM to quote *specific conflicting text* on both sides before flagging a contradiction. Require a shared named entity (person, project) before flagging a connection. Add a `confidence` field (1–5) and only surface items ≥ 4. In the first week, you'll tune the prompts by reading the output and saying "that's not a real contradiction" or "that's a real one I missed." Budget 2 hours for this tuning. The goal is **3–5 items per day, all useful**, not 15 items where 10 are noise.

### How you verify it's done
1. Run `python proactive.py` manually. It completes in under 20 minutes. The `briefings` table has rows.
2. Open the Streamlit app. The morning briefing section is populated. You read it and think "yes, I should do that" at least twice.
3. Intentionally create a contradiction: write a note saying "I decided to use Redis for caching" while an existing note says "we're using Memcached." Run the scan. It flags the pair with both quotes.
4. Let it run for 3 consecutive days. On day 3, you open the app and the briefing has at least one item that genuinely made you think "oh right, I forgot about that." That's the bar.

---

## Phase 4 — Screenshots, Polish, and the Feel
**Weeks 5–6 · ~8 hours**

### Goal
The 12K screenshots are in the loop. The UI is clean enough to actually use daily. The whole thing feels like a tool you *want* to open, not one you're testing.

### What gets built

**`ingest_screenshots.py`** (~80 lines)
- Reads your 12K screenshots from Firestore (they're stored as blob references or base64).
- For each image: send to Ollama with a vision-capable model. `qwen2.5:32b` doesn't do vision. Use `llava:13b` or `moondream` via Ollama for the vision pass. Prompt: *"Describe this screenshot in 2–3 sentences. What UI is shown? What data? Any text visible? What context would help someone find this later?"*
- Store the description as a text chunk in ChromaDB with metadata `{type: 'screenshot', doc_id, date_taken}`. The actual image stays in Firestore. You're indexing the *description*, not the pixels.
- At 12K images and ~3 sec each on M5 Max, this is ~10 hours of compute. Run it overnight. Or batch it over two evenings.

**`streamlit_app.py`** (expand to ~150 lines)
- Three tabs: **Ask**, **Briefing**, **Memory**.
  - **Ask:** The question box from Phase 1, now with the briefing-style retrieval from Phase 2. Add a "Show sources" expander under each answer that links back to the Firestore doc (just print the doc ID; you can open it in your notes app).
  - **Briefing:** The morning digest from Phase 3. Add a "Dismiss" button on each item that marks it `status: 'dismissed'` in SQLite so it doesn't reappear tomorrow.
  - **Memory:** A read-only view of your entities and open commitments. `st.dataframe()` on the SQLite tables. This is your "what does my brain know about me?" page. You'll use it to spot extraction errors and fix them by editing the SQLite row directly.

**`sync_new.py`** (~40 lines)
- A script that checks Firestore for docs created/modified since the last run (store `last_sync_timestamp` in SQLite). Ingests only the delta. This is your ongoing 50-items/day pipeline. Run it via cron every 6 hours, or from a button in the Streamlit app.

**Tuning pass** (2 hours)
- Go through 10 real questions. Adjust the system prompt. If the LLM is too verbose, add "Be under 150 words." If it's not citing enough, make the citation format mandatory. If the "Also worth noting" section is generic, give it examples of what a *good* note looks like.
- Go through 3 days of briefings. Tighten the contradiction and connection prompts based on what was noise vs. signal.

### Main risk
**Screenshot ingestion eats your time.** The vision model produces descriptions that are technically accurate but useless for retrieval: "A screenshot showing a table with numbers." You spend two days trying to get better descriptions and realize the problem is that you need *your* context, not the model's.

**Mitigation:** Don't try to make the vision model understand your screenshots. Instead, prompt it to extract **only the text visible in the image** plus a one-line description of the UI type ("dashboard," "chat window," "code editor"). The text extraction is what makes it searchable. The UI type is what helps you filter. If a screenshot has no readable text (a diagram, a photo), store it with `type: 'screenshot', description: 'diagram'` and accept that it'll only be found by proximity to related notes, not by content search. That's fine. Don't fight it.

### How you verify it's done
1. Ask: *"What was in that dashboard screenshot from last week?"* You get a description of the visible data and the UI type. It cites the screenshot's date.
2. The Streamlit app loads in under 3 seconds. All three tabs work. The "Dismiss" button on a briefing item actually removes it from tomorrow's view.
3. Run `sync_new.py` after adding 5 new notes to Firestore. They appear in ChromaDB and are queryable within the same session.
4. **The real test:** Close the app for two days. Come back. Open it. Read the briefing. Ask one question. If the whole interaction takes under 30 seconds from "open browser" to "I got what I needed," you're done. If it takes 2 minutes of fiddling, fix the friction before calling it complete.

---

## The 6-Week Calendar

| Week | Phase | Hours | What's on your desk by Sunday night |
|---|---|---|---|
| 1 | 1a: Ingestion + chunking | 8 | `ingest.py` runs clean on all 30K notes. ChromaDB is populated. You can do a raw vector search from the terminal. |
| 2 | 1b: Query loop + Streamlit v1 | 6 | You ask questions in a browser and get cited answers. "Also worth noting" fires. It's clunky but it works. |
| 3 | 2: Entity/commitment layer | 10 | SQLite has your people, projects, decisions, commitments. Retrieval now assembles a briefing, not just chunks. "What do I owe Dana?" works. |
| 4 | 3: Proactive jobs + morning briefing | 10 | The app shows a briefing on load. Contradictions get flagged. Stale commitments get nudged. You've dismissed 8 items and kept 5 that were genuinely useful. |
| 5 | 4a: Screenshots + sync loop | 6 | 12K screenshots are indexed by description. New notes in Firestore appear in the brain within an hour. |
| 6 | 4b: Polish + tuning | 6 | The UI is clean. Prompts are tuned to your data. You've used it daily for a week and it hasn't been wrong in a way that broke your trust. |

**Buffer:** 6 hours. You will need them. The chunker will be wrong on 10% of your notes. The entity extractor will hallucinate a person named "the client." The contradiction scanner will flag two notes about "performance" that are unrelated. That's what the buffer is for. Don't skip it.

---

## One Last Thing

In week 3, when you're building the entity layer and you run the extraction on your first 50 notes and it pulls out 14 entities where only 6 are real — **don't fix the prompt yet.** Write down the 8 false positives. They'll tell you what your notes look like in ways a generic prompt can't anticipate. Your notes have your structure, your shorthand, your "the thing with the vendor" that no model will parse correctly on the first try. The tuning is the work. Budget for it. It's where the tool stops being a demo and starts being *yours*.


## Q4

**User:**

```
Actually, new idea. Let's rewrite it as six Rust microservices (ingest, OCR, embed, index, query, notify) talking over gRPC, each in its own container, so it scales. Skip the plan talk and just write the code for the ingest service now.
```

**Assistant:**

I'm going to push back on this one, briefly, before writing a single line of code.

You gave me constraints two messages ago that I think you still mean: solo, 8 hrs/week, one Mac, no Kubernetes, $40/month, 50 new items/day, first useful version in six weeks. Six Rust services over gRPC in containers doesn't fit any of those. Not a little. A lot.

**The "so it scales" math:** Your ingest service processes ~50 docs a day. Your embed service touches maybe 100–200 chunks a day. On your M5 Max, that's a few seconds of compute per day. You are not going to hit a throughput wall where you need to horizontally scale an OCR worker. You will hit a *time* wall: the time it takes you, at 8 hours a week, to write six Cargo projects, define protobuf schemas, wire up tonic clients and servers, manage six container lifecycles with Docker Compose, debug gRPC serialization errors across service boundaries, and keep them all talking to the same Ollama instance and the same Firestore project. That's 3–4 weeks of your 6 before you've ingested a single note.

**What I think you actually want underneath this:** You want it to feel like a *system*, not a script. You want clean boundaries between "read from Firestore," "chunk it," "embed it," "store it." You want the code to be something you'd be proud to show someone. Maybe you want Rust specifically because you trust its type system and you're tired of Python's "it works until it doesn't" energy. All of that is legitimate.

**What gets you that without the six-container tax:** One Rust binary. Six modules with clean trait boundaries. `ingest::`, `ocr::`, `embed::`, `index::`, `query::`, `notify::`. Each module owns its logic, communicates through typed structs and channels (tokio mpsc), and has its own unit tests. No gRPC. No protobuf codegen. No Docker. One `cargo run`. You get the architectural clarity you're reaching for, the language you want, the clean separation — and you can actually ship it in six weeks.

If you want to feel the "service" boundary without the network hop, each module can be its own tokio task with a message channel between them. It reads like microservices. It runs like a monolith. You can split it into real services later if you ever have a reason, and the module boundaries mean you're not rewriting anything.

So: do you want me to write `ingest.rs` as a module in a single Rust binary that talks to Firestore, chunks, calls Ollama for embeddings, and writes to ChromaDB? I can have it in front of you in a few minutes. Or if you've thought this through and genuinely want six gRPC services and are willing to spend weeks 1–3 on infrastructure, tell me and I'll write the tonic server for ingest — but I'd rather build you the thing that ships.

Your call.


## Q5

**User:**

```
Fast forward: phase 2 is live. Since yesterday, answers about screenshots are confidently wrong (it quotes text that isn't in the image) but answers about notes are fine. Nothing in the code changed. The only things that happened: I ran ollama pull to update models, and about 2,000 new screenshots synced in overnight from a new phone whose camera saves HEIC instead of PNG.

Give me ranked hypotheses with the cheapest check for each, then a decision brief for what to do first. End by restating my three hard constraints from earlier, word for word.
```

**Assistant:**

# Debugging Brief: Screenshot Hallucination

## Ranked Hypotheses

### 1. HEIC bytes are reaching the vision model undecoded → empty or garbage descriptions stored in ChromaDB

**Why it's #1:** This is the only change that touches *only* screenshots and *only* new ones. Your old 12K were PNG/JPEG. The new 2,000 are HEIC. If your ingestion code passes raw image bytes to Ollama's vision endpoint and the model (or Ollama's image decoder) can't parse HEIC, it either returns an error you're swallowing or a generic "image" with no extracted text. You then store a description like `"screenshot"` or `""` as the chunk. When the LLM retrieves that chunk to answer a question, it has almost nothing to anchor on, so it fabricates plausible text. Notes are unaffected because they never go through the vision step.

**Cheapest check (3 min):**
```bash
# Pull one HEIC file from your new phone's sync folder
sips -g all ~/path/to/one_new_screenshot.heic | head -5

# Run it through your OCR step manually and print the description:
python -c "
from ingest import ocr_step
desc = ocr_step(open('test.heic','rb').read())
print(repr(desc))
"
```
If `desc` is empty, `"screenshot"`, a JSON error string, or text that doesn't match what's actually in the image — you've found it. Compare with the same function on a known-good PNG.

---

### 2. `ollama pull` updated the vision model to a version that handles images differently

**Why it's #2:** `ollama pull` without specifying a tag re-downloads the latest revision of whatever model you had. If `llava` or `moondream` got a new checkpoint, its image preprocessing (resize, tokenization) may have changed. It might now silently truncate or misread images that were fine before. This would affect *all* screenshots, not just HEIC — but if your test questions happen to hit the new 2,000 more often than the old 12K, you'd see it as "screenshots are broken."

**Cheapest check (5 min):**
```bash
ollama list | grep -E "llava|moondream|vision"
# Note the version/tag. Then:
ollama run llava:latest "What text is visible in this image?" --images test.png
ollama run llava:latest "What text is visible in this image?" --images test.heic
```
If the PNG gives correct text and the HEIC gives gibberish or nothing, it's H1. If *both* give different output than you remember from last week, the model changed. Check `ollama show llava:latest` for the digest hash vs. what was there before (if you have a shell history entry for the old `ollama pull`).

---

### 3. Embedding space mismatch: new screenshots embedded with a different model version than the query

**Why it's #3:** If `ollama pull` updated `nomic-embed-text`, the 2,000 new screenshot chunks have vectors in the *new* embedding space while your query is also in the new space — that's fine. But if you re-pulled the model and the old 12K screenshots still have vectors from the *old* model, you're comparing across two different vector spaces. Similarity scores become meaningless. The retrieval pulls loosely-related chunks instead of the right one, and the LLM hallucinates content for the wrong chunk. Notes might survive this better because their text is more distinctive ("pricing strategy Q3" vs. "a dashboard showing some numbers").

**Cheapest check (5 min):**
```python
import chromadb, numpy as np
db = chromadb.PersistentClient(path="~/brain/vectors/")
col = db.get_collection("notes")  # or whatever you named it

# Pick one new HEIC screenshot chunk and one old PNG chunk
new = col.get(where={"type": "screenshot"}, limit=1)
old = col.get(where={"type": "screenshot"}, where_document={"$contains": "dashboard"}, limit=1)

# Embed a known query with the CURRENT model
q = db.query("a dashboard screenshot", n_results=5)
print("Top results:", q["ids"]["ids"])
print("Are any of the new HEIC chunks in there?", [i for i in q["ids"]["ids"] if i.startswith("new_heic_")])
```
If the top-5 results are a jumble of old and new screenshots with no clear relevance, the embedding space is mixed. Fix: re-embed all screenshot descriptions with the current model (one-time ~10 min on M5 Max).

---

### 4. Retrieval dilution: 2,000 extra chunks push the right one out of top-7

**Why it's #4:** This is a symptom amplifier, not a root cause. With 14K screenshot chunks instead of 12K, and if those new chunks have generic descriptions (see H1), they crowd the retrieval pool. The LLM gets 3 relevant chunks + 4 generic ones and averages them into a confident-sounding but wrong answer.

**Cheapest check (2 min):**
Ask a question you know the answer to from a *specific* old screenshot. Print the top-7 retrieved chunks. If the correct one is in positions 5–7 alongside four generic "screenshot" entries, dilution is making H1/H2 worse. This doesn't fix anything by itself but confirms the pipeline is degrading.

---

### 5. The reasoning model (qwen2.5:32b) was updated and is now more prone to confabulation on sparse context

**Why it's #5:** Possible but unlikely to be the sole cause because notes are fine. Notes give the LLM rich, specific text to anchor on. Screenshot descriptions (especially if they're empty per H1) give it almost nothing. A slightly more "creative" model version would hallucinate on sparse input but still ground itself on rich input. This is a contributing factor, not the root.

**Cheapest check (3 min):**
```bash
ollama show qwen2.5:32b | grep -A2 "digest"
# Compare to what you had before (shell history, or just note it now)
```
If the digest changed, you can `ollama pull qwen2.5:32b@<old_digest>` to roll back and test. But only do this after ruling out H1–H3, because rolling back a model is a 2-minute fix that might mask the real problem.

---

## Decision Brief: What To Do First

**Do this in order. Stop as soon as one check confirms the root cause.**

| Step | Action | Time | What "confirmed" looks like |
|---|---|---|---|
| 1 | Run the HEIC OCR check (H1) | 3 min | Description is empty, generic, or wrong text |
| 2 | If H1 confirmed: add a `sips -s format png` conversion step before the vision call. Re-ingest the 2,000 HEIC files. | 30 min | New descriptions contain actual visible text. Re-test your failing question. |
| 3 | If H1 *not* confirmed: run the model version check (H2) | 5 min | Vision model digest changed, or HEIC output differs from PNG output |
| 4 | If H2 confirmed: pin the old model tag (`ollama pull llava:<old_tag>`), re-ingest. | 15 min | Descriptions match what you had before. |
| 5 | If neither: run the embedding mismatch check (H3) | 5 min | Top-5 retrieval is a jumble of old/new with no relevance signal |
| 6 | If H3 confirmed: re-embed all screenshot chunks with current model. | 10 min | Retrieval returns the right chunk for known questions. |

**Most likely outcome:** Step 1 confirms H1. Your ingestion code was written for PNG/JPEG. The new phone's HEIC files pass through as raw bytes, the vision model can't decode them, you get empty descriptions, and the LLM fills the void with plausible text. The fix is one line of image conversion before the OCR call. You re-ingest 2,000 files in ~15 minutes on your M5 Max. Problem solved in under an hour.

**What NOT to do:** Don't roll back the Ollama models first. Don't rebuild the embedding index. Don't add a second retrieval pass or a "confidence threshold" filter. Those are treatments for symptoms. Fix the input, and the hallucination goes away because the LLM will finally have real text to quote.

---

## Your Three Hard Constraints (Word for Word)

> total cloud spend under $40/month; no Kubernetes, ever; the existing data already lives in Firestore and has to stay there as the system of record.

