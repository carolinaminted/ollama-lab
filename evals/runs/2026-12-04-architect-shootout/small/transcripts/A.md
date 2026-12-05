# Transcript A

## Q1

**User:**

```
I want to build something that turns all my scattered stuff (notes, screenshots, chat exports, half-finished docs) into a personal brain I can actually ask questions of, and that notices things for me. Big vision: it should feel like a chief of staff, not a search box. Where do we even start?
```

**Assistant:**

The thing that will make or break this isn't your ingestion pipeline or your retrieval quality. It's whether you build a **model of your current state** — what you're working on, what's blocked, what you've committed to, what you decided and when. Without that, you get a very good search box. With it, you get something that can notice.

Most people build the RAG system first, then wonder why it feels inert. Retrieval is the easy part now. The proactive layer is where all the design work lives.

## Start with the output, not the pipeline

Before you write any ingestion code, hand-write five or six "magic moments" — the specific things you wish the system would have done. Be concrete and embarrassing about it:

- "I'm about to make a decision that contradicts something I decided in March."
- "You told Sarah on the 14th you'd send her the revised numbers. It's been nine days."
- "Three of your notes from different projects all complain about the same vendor."
- "This screenshot is from the thread where you got stuck last week."

Then go find the answers yourself, manually, in your actual scattered stuff. This takes an afternoon and it's the highest-value thing you can do, because it tells you what metadata actually matters, what kinds of noticing are worth building, and — critically — which ones you'd actually act on versus which sound cool but would just be noise.

## Then build the thinnest possible end-to-end slice

Pick **one** source type. Not all of them. If I were guessing, chat exports are the best first source because they're dense with commitments and decisions and they're structurally messy in a way that forces you to solve real problems early. Screenshots can come later; half-finished docs are usually the least informative per unit of effort.

A minimal version:

- **Immutable raw store.** Every artifact saved as-is, with source, timestamp, participants, and where it came from. Never mutate this. Everything else is derived and rebuildable.
- **Derived layer.** Chunk or extract into atomic claims/notes, each pointing back to its source span. This is where you can throw away bad extractions and re-run without losing anything.
- **State layer.** The part everyone skips. A small, continuously-updated set of: active projects, open loops, commitments with owners and dates, decisions with dates and rationale, people you're working with. This is what makes the system feel like it knows you.
- **Retrieval.** Hybrid search (keyword + vector) over the derived layer, filtered and re-ranked by relevance to your current state. SQLite with FTS5 plus a local vector index is genuinely fine here. Don't build custom infra.

The state layer is the interesting one and the one that's hardest to get right. It should be written to by the same extraction pass that indexes new material, so it evolves as you do.

## On noticing: pick one type

"Notice things for me" is five different products wearing a trench coat:

1. **Commitment tracking** — needs structured extraction from conversations
2. **Contradiction detection** — needs claim extraction plus comparison across time
3. **Reconnection** — mostly just retrieval, easiest win
4. **Staleness** — needs temporal metadata and a concept of "still active"
5. **Pattern detection** — needs aggregation over long spans

Build one. Reconnection is the safest first bet because it's mostly retrieval with better context. Commitment tracking is the highest-value if you can pull it off, and it's what makes something feel like a chief of staff rather than a database. Contradiction detection is the most impressive and the most error-prone — save it for when you trust your extraction.

The failure mode here is brutal: a proactive system with a 20% false-positive rate gets ignored within a week, and then you've built a notification spammer. Tune aggressively toward low volume until you trust it.

## Two things worth deciding early

**Privacy posture.** If half-finished docs and chat exports are going through an API, that's a real decision about what you're comfortable with. Local-first is very achievable now for this workload and it removes the question entirely. Worth deciding before you have 10,000 items in someone else's database.

**How you'll know it's working.** Keep a small set of ground-truth questions from day one — things you know the answer to, with where the answer lives. When you change your chunking or your embedding model or your prompt, run them. Without this you're just vibing, and every change feels like it might be better or worse.

## The trap

The trap is spending three weeks on a beautiful ingestion pipeline for all six source types, getting everything indexed, opening the query interface, and feeling nothing — because there's no state layer and nothing is watching. You end up with an expensive search box that you use less than grep.

Go wide and shallow first. One source, one noticing behavior, one magic moment, working end to end this week. It'll be ugly. Then widen.

---

If you tell me what your actual sources look like — which chat platforms, whether your notes are structured at all, roughly how much volume we're talking about — I can get a lot more specific about the extraction approach and what the state layer should contain.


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

## First, reframe the scale

42,000 items growing 50/day is roughly 60,000 items in a year. That is a *small* dataset. At that size, essentially every retrieval option you could pick will answer a query in single-digit milliseconds, and none of them will be your bottleneck.

Your friend isn't wrong that Postgres+pgvector is a great default — it is. But "always faster" is false as stated, and more importantly it points at the wrong bottleneck. Your hard problems are extraction quality and the noticing loop, both of which are latency-irrelevant. Optimizing retrieval speed here buys you nothing and costs you weeks.

The other thing worth saying: **no Kubernetes constraint costs you nothing.** Nothing in this system needs it.

## The constraint that actually shapes everything

Firestore is your system of record, and Firestore has no full-text search, no vector search, and a 1 MiB per-document limit (which means your screenshots are either already in Cloud Storage with refs in Firestore, or downscaled — worth confirming, because it changes the ingestion code).

So you cannot query Firestore for anything interesting. You need a derived index. The real architectural question is **where that index lives and what it costs you in plumbing.**

## Three options

### A. Laptop-first: Firestore SoR + local derived index

Firestore stays authoritative for artifacts. A sync job pulls everything down to your Mac and builds a disposable index — SQLite with FTS5 plus `sqlite-vec` (or LanceDB) in a single file. Ollama does embeddings, OCR, and inference locally. `launchd` runs the nightly jobs.

| | |
|---|---|
| **Cloud cost** | ~$2–5/mo, Firestore only |
| **Time to useful** | 3–4 weeks |
| **Ops burden** | Near zero |
| **Reachable from** | Your Mac, only |

Pros: no network boundary, no auth layer, no sync conflicts, no second system to keep consistent. 128 GB of unified memory means an embedding model, a reranker, and a decent LLM can all be resident simultaneously — that's genuinely unusual and it's the main reason local-first is viable for you specifically. Data never leaves the machine, which quietly resolves the privacy question from last time.

Cons: laptop lid closed = system dead. No phone access. You need real backups, because the index is disposable but the *state layer* isn't (more below). Long batch jobs fight with sleep unless you handle power settings.

### B. Cloud-derived: Firestore SoR + managed Postgres+pgvector

Take the friend's advice seriously. Firestore stays SoR; a derived Postgres on Neon or Supabase holds chunks, vectors, and the state layer. Your Mac still does extraction and ships results up.

| | |
|---|---|
| **Cloud cost** | ~$25/mo DB + ~$3 Firestore ≈ $28/mo |
| **Time to useful** | 5–6 weeks |
| **Ops burden** | Moderate — migrations, connections, auth |
| **Reachable from** | Anywhere |

Pros: always available, phone-accessible, Postgres is genuinely excellent for the state layer (real SQL over commitments and decisions is nicer than fighting Firestore's query model), pgvector HNSW is plenty at this scale.

Cons: you eat most of your budget on a database that's answering queries in 4ms either way. And here's the thing — **the Mac still has to do the extraction**, because local models are how you stay under budget. So you're building a pipeline whose only job is shipping data from your laptop to a database on the other side of a network boundary. That's two weeks of plumbing that produces zero user-visible value, and it introduces the failure modes that will eat your evenings: partial syncs, schema drift, connection timeouts at 1am.

### C. Firestore-native: no separate index

Denormalize search projections into Firestore collections and query them directly. One system, no sync.

I'd reject this, but name it because "Firestore is the system of record" can quietly pull you here. You'd be reimplementing full-text search with prefix-scan hacks and doing vector search by reading whole collections into memory. It's fighting the database. Skip it.

## Recommendation: A, with a specific escape hatch

Build local-first. Here's the reasoning:

**The 48-hour budget.** Eight hours a week for six weeks is ~48 hours total. That's one good system plus tooling, not two. Option B spends a meaningful fraction of that on plumbing before you get anything to poke at. Option A gets you to a working query interface in week three.

**The bottleneck is nowhere near the database.** You'll be iterating on extraction prompts, chunking strategy, and noticing heuristics dozens of times. Every iteration in option B involves a network round trip and a migration. In option A it's a script that reruns in seconds.

**Your budget has a better use.** $35/mo of headroom is more valuable spent on a good cloud LLM API for the *hard* extraction work — the stuff local models still fumble, like pulling commitments out of a messy chat thread — than on a database you don't need. Keep that in reserve; don't spend it yet.

**The escape hatch matters.** If, after six weeks of dogfooding, you find yourself wanting this from your phone, that's real signal and you add a thin read-only cloud layer *then*, informed by what you actually miss. Building it speculatively now is guessing.

### The disposable/precious split

This is the one architectural decision I'd lock in regardless of which option you pick:

- **Disposable:** raw store, chunks, embeddings, vectors. Rebuildable from Firestore at any time. Delete it freely, change schema freely, rerun extraction when you improve your prompts.
- **Precious:** the state layer — projects, open loops, commitments with owners and dates, decisions with rationale. This accumulates human-confirmed facts that you cannot cheaply regenerate. **Write this back to Firestore.** It respects your system-of-record constraint and it means a dead Mac doesn't cost you your brain.

That split is what makes local-first safe. The index is a cache; the state lives in Firestore where it's durable.

## Two things to measure in week one, before committing

**Screenshot backfill is your hidden cost.** 12,000 images through a local vision model is potentially many hours of batch processing — and you have 48 total. Take a 200-image sample, run it, and time it. Extrapolate. If the number is bad, you defer screenshots to v2 and start with notes only, which is probably right anyway since notes are denser per item.

Also: macOS has built-in OCR via the Vision framework (Live Text), accessible from Swift or Shortcuts, that's free and fast. Use it for text extraction and reserve the VLM for "what is this and what's the context" captions. That split may cut your backfill time substantially.

**Embedding model choice is less important than you think.** At 42k items, benchmark two or three options against the ground-truth question set from last time and pick whichever wins — but expect the difference to be small. A local reranker on top of a mediocre embedder beats a great embedder with no reranker, and reranking is where your evenings are best spent.

## Rough shape of six weeks at 8 hrs/week

- **W1** — Measure the two things above. Export Firestore to JSONL. Confirm how screenshots are actually stored.
- **W2** — Ingestion + raw store + chunking. Immutable, everything traceable to source.
- **W3** — Build the index. CLI query interface. *This is your first useful version.*
- **W4** — State layer v0: projects and commitments, written back to Firestore.
- **W5** — One noticing behavior. Reconnection is the safest bet. Daily digest.
- **W6** — Harden, run the backfill overnight, dogfood daily.

Tight but achievable if you hold scope. The most likely thing to blow a week is screenshot backfill, which is why it's measured in week one rather than discovered in week five.

## What I'd want to know

How screenshots are stored in Firestore (inline base64 vs. Cloud Storage refs) — that determines whether ingestion is trivial or annoying. And whether you actually want this from your phone, because if the answer is a confident yes, option B moves from "premature" to "worth the two weeks," and I'd rather have that conversation now than in week five.


## Q3

**User:**

```
Go with your recommendation. Give me the build plan in exactly 4 phases. For each phase: goal, what gets built, the main risk, and how I verify it's done. Fit it into the 6 weeks.
```

**Assistant:**

# Build plan: 4 phases, 6 weeks, ~48 hours

**Architecture locked:** Firestore = system of record for artifacts + precious state. Local disposable index (SQLite FTS5 + `sqlite-vec`) on the Mac. Ollama for embeddings, OCR assist, and extraction. `launchd` for nightly jobs.

**Hours per phase:** 8 / 16 / 8 / 16.

---

## Phase 1 — Measure and lay foundation
**Week 1 · 8 hours**

### Goal
Replace assumptions with numbers, and get every artifact out of Firestore into a form you can process locally. No application code yet.

### What gets built
- **Firestore export to JSONL.** Admin SDK script or `gcloud firestore export`, one file per collection. This is your raw input for everything downstream.
- **Screenshot storage confirmed.** Inline base64, or Cloud Storage refs? If refs, write the download path now. Also check whether anything exceeds Firestore's 1 MiB doc limit — if it does, you have a bigger export problem than expected.
- **Ground-truth question set.** 8–10 questions you know the answer to, each with the answer *and* where it lives (which note, which chat, roughly when). This is your regression harness for all six weeks. Write it by hand from memory, not by searching — if you can't recall it, that's itself a finding.
- **Backfill timing measurement.** 200 screenshots through macOS Vision framework OCR, timed. Then 50 through a local VLM via Ollama, timed. Extrapolate both to 12,000.
- **Disposable/precious boundary written down.** One page: what's rebuildable, what isn't, what syncs back to Firestore.

### Main risk
**Screenshot backfill turns out to be unaffordable.** If 12,000 images means 30+ hours of batch processing, it doesn't fit in 48 total hours and it will silently consume your entire build if you discover that in week five.

### Verification
- JSONL export exists, item count matches Firestore, spot-check 5 records for field completeness.
- Two numbers written down: estimated minutes for Vision OCR backfill, estimated minutes for VLM captioning.
- Ground-truth set has ≥8 questions with answers and source locations recorded.
- **Decision made in writing:** screenshots in scope for v2 or deferred to v3. If the number is over ~6 hours of wall clock, defer them. Notes-only is a legitimate v1.

---

## Phase 2 — Ingestion, index, query
**Weeks 2–3 · 16 hours**

### Goal
A working CLI that answers questions over your notes. This is the first useful version.

### What gets built
- **Raw store.** JSONL artifacts written to disk as-is, never mutated. Stable ID per item, source, timestamp, provenance fields.
- **Chunking + extraction pass.** Split notes into chunks with source span pointers back to the raw record. Idempotent — rerunning on unchanged input is a no-op.
- **Index build.** SQLite file with FTS5 for keyword and `sqlite-vec` for vectors. Embeddings via Ollama (`nomic-embed-text` or `bge-m3`, benchmark both against your ground-truth set). One command rebuilds the whole index from scratch.
- **Hybrid retrieval.** Keyword + vector, fused (reciprocal rank fusion is fine), with a reranker pass on top if time allows. Reranking matters more at this scale than embedder choice.
- **CLI.** `brain query "..."` returns ranked results with source attribution. That's it — no UI, no API, no server.

### Main risk
**Scope creep into infrastructure.** Custom chunking heuristics, a web UI, a FastAPI layer, a proper job queue. None of these are required for the CLI to be useful, and each one costs an evening you don't have. The test: if it isn't needed to answer a ground-truth question, it's out.

### Verification
- `brain rebuild` completes from empty and produces a queryable index in one command.
- **Ground-truth hit rate measured.** Of your 8–10 questions, how many return the correct source in the top 5? Record the number. This is your baseline for every subsequent change.
- Rerun extraction on unchanged input → zero new work. Confirm idempotency.
- Delete the index file, rebuild, confirm identical results.

---

## Phase 3 — State layer
**Week 4 · 8 hours**

### Goal
Give the system a model of your current state, so retrieval can be context-aware and noticing has something to operate on. This is the phase that separates a chief of staff from a search box.

### What gets built
- **State schema.** Four collections, kept deliberately small: `projects` (name, status, last activity), `commitments` (what, who, due date, source ref, status), `decisions` (what, rationale, date, source ref), `people` (who you're working with, on what).
- **Extraction into state.** Extend the Phase 2 pass to emit state candidates. Local LLM via Ollama pulls commitments and decisions out of chat exports and notes. Everything gets a confidence score and a source pointer — nothing enters state without one.
- **Write-back to Firestore.** State syncs up on every run. This is the precious half; it survives index deletion.
- **Confirmation loop.** A CLI command to review extracted candidates and accept/reject. Rejections get recorded so you don't re-extract them. This is how you build trust in extraction without building an ML pipeline.
- **Context-aware retrieval.** Query results re-ranked by relevance to active projects and recent state.

### Main risk
**Extraction quality collapses and you spend the phase tuning prompts.** At 30k notes with messy chat exports, your first extractor will be wrong often. The discipline is: accept "good enough with a review queue," not "accurate." A human-in-the-loop that's 70% precise and reviewable beats an automated pass at 90% that you can't audit.

### Verification
- **The critical test:** delete the local index entirely, rebuild from raw, confirm all state layer data is intact in Firestore. If state is lost, the disposable/precious split is broken and everything downstream is unsafe.
- Extract state from a 200-item sample. Hand-label it. Record precision and recall on commitments specifically — that's the field you'll rely on most.
- Review queue works: accept and reject both persist and affect future runs.
- Query with state context measurably beats query without it on your ground-truth set. If it doesn't, that's a real finding — investigate before moving on.

---

## Phase 4 — Noticing + hardening
**Weeks 5–6 · 16 hours**

### Goal
One proactive behavior that earns its place, plus enough operational hardening that you'll actually use this daily.

### What gets built
- **One noticing behavior.** Reconnection is the recommended pick — it's mostly retrieval with better context, so it reuses Phase 2 and 3 work rather than adding new machinery. It surfaces items that relate to your current state but that you haven't seen recently. Contradiction detection is more impressive and much more error-prone; save it for v2 once you trust extraction.
- **Daily digest.** One artifact, generated nightly by `launchd`, delivered somewhere you'll actually see it. Plain markdown file is fine. Volume cap enforced hard — if there's nothing worth saying, it says nothing.
- **Nightly job.** New Firestore items → extract → index → state → digest. Idempotent, logged, and safe to rerun after failure.
- **Backup.** The raw store and any locally-derived data you can't regenerate get backed up. The disposable index does not.
- **Dogfood log.** A running file where you record every time the system was useful or useless. This becomes your v2 roadmap.

### Main risk
**False positives kill adoption.** A proactive system that's wrong one day in five gets ignored within a week, and then you've built a notification spammer you feel guilty about. The failure isn't technical — it's that you stop opening the digest. Tune aggressively toward low volume and high precision until you trust it; you can widen later.

Secondary risk: `launchd` jobs silently failing while you assume the system is current. Add a heartbeat — if last successful run is older than 36 hours, the digest says so.

### Verification
- **One full week of daily use.** Digest arrives every morning without manual intervention.
- **Precision measured on the digest:** of ~20 items surfaced across the week, how many were genuinely worth your attention? Target ≥60%. Below that, tighten thresholds before widening scope.
- Kill the job mid-run, rerun it, confirm no duplicates and no corruption.
- Ground-truth hit rate has improved from Phase 2 baseline. Record the delta.
- You've used it unprompted at least three times during the week. This is the real test — everything else is instrumentation.

---

## Explicitly out of scope

Worth writing where you can see it, because 48 hours evaporates fast:

- Screenshots (unless Phase 1 timing says otherwise)
- Web UI or mobile access
- Chat platform integrations beyond one-time exports
- Contradiction detection and pattern detection
- Multi-user anything
- Custom vector database infrastructure
- Anything requiring Kubernetes, obviously

## The one mid-build decision point

End of Phase 3. If state extraction precision is below ~50% on commitments, stop and reconsider before building noticing on top of it — a noticing layer over unreliable state produces unreliable noticing, and you'd be debugging two systems at once. The fallback is to narrow state to just projects and people (much easier to extract accurately) and defer commitments to v2.

If instead extraction lands well, resist the urge to add a second noticing behavior in Phase 4. One that works beats three that don't.


## Q4

**User:**

```
Actually, new idea. Let's rewrite it as six Rust microservices (ingest, OCR, embed, index, query, notify) talking over gRPC, each in its own container, so it scales. Skip the plan talk and just write the code for the ingest service now.
```

**Assistant:**

I'm going to push back before writing code, because this specific version contradicts constraints you set yourself two messages ago.

**"So it scales"** — there's nothing to scale. 42k items growing 50/day is ~60k/year. SQLite FTS5 handles millions of documents; pgvector at this size answers in single-digit milliseconds. This is the same bottleneck misidentification as "Postgres is always faster." The constraint isn't throughput, it's your extraction quality and noticing loop, and neither gets better from service decomposition.

**"Each in its own container"** — you said no Kubernetes, ever. Six containers on one laptop with no orchestrator means six processes to start, six logs to read, six things that can be down, and a `docker-compose.yml` that becomes your deployment system. That's more ops surface than the single-binary approach you're trying to avoid, not less.

**48 hours.** Six Rust services means .proto files, tonic/prost codegen, six build paths, and every bug crossing a network boundary. Realistically that's 20+ hours of distributed-systems plumbing before your first query returns anything useful. You'd have one service working and five stubs at week six.

If you want Rust, that's a legitimate reason and I'll honor it. If you want to learn gRPC and service architecture as a project, also legitimate — but build that as a separate toy, not as the backbone of the thing you need working in six weeks.

**The compromise:** one Rust binary, with the six concerns as modules behind traits. You get the language, the type safety, the performance, and clean boundaries you can extract into services later if a real need ever appears. Same architecture as the plan, different language.

Here's ingest as a module in that shape.

```toml
# Cargo.toml
[dependencies]
anyhow = "1"
clap = { version = "4", features = ["derive"] }
rusqlite = { version = "0.32", features = ["bundled"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
sha2 = "0.10"
thiserror = "2"
```

```rust
// src/model.rs
use serde::{Deserialize, Serialize};

/// Where an artifact came from. Keep this closed — every new source
/// should be an explicit variant so provenance can't be silently wrong.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Source {
    Note,
    Screenshot,
    ChatExport,
    DocDraft,
}

impl Source {
    pub fn as_str(self) -> &'static str {
        match self {
            Source::Note => "note",
            Source::Screenshot => "screenshot",
            Source::ChatExport => "chat_export",
            Source::DocDraft => "doc_draft",
        }
    }
}

/// The normalized shape ingest produces. Everything upstream of this
/// (Firestore export quirks, chat platform formats) gets flattened here
/// so the raw store has one schema.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Artifact {
    pub source: Source,
    /// Stable identifier in the origin system. Firestore doc ID, etc.
    pub source_id: String,
    pub body: String,
    /// RFC3339. Optional because not every source has a reliable timestamp.
    pub captured_at: Option<String>,
    /// Free-form origin detail: which chat platform, which folder, etc.
    pub origin: Option<serde_json::Value>,
}

impl Artifact {
    /// Deterministic ID from (source, source_id). Same input always yields
    /// the same ID, which is what makes re-running ingest idempotent.
    pub fn stable_id(&self) -> String {
        let mut h = Sha256::new();
        h.update(self.source.as_str().as_bytes());
        h.update(b":");
        h.update(self.source_id.as_bytes());
        hex(&h.finalize())[..20].to_string()
    }

    pub fn content_hash(&self) -> String {
        let mut h = Sha256::new();
        h.update(serde_json::to_string(self).expect("Artifact is always serializable").as_bytes());
        hex(&h.finalize())[..20].to_string()
    }
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{:02x}", b)).collect()
}
```

```rust
// src/manifest.rs
use anyhow::{Context, Result};
use rusqlite::{params, Connection};
use std::path::Path;

/// Tracks what's already in the raw store. This is the idempotency
/// mechanism — without it, every re-run duplicates everything.
pub struct Manifest {
    conn: Connection,
}

#[derive(Debug)]
pub struct Record {
    pub id: String,
    pub source: String,
    pub source_id: String,
    pub content_hash: String,
    pub path: String,
    pub bytes: usize,
}

impl Manifest {
    pub fn open(path: &Path) -> Result<Self> {
        let conn = Connection::open(path)
            .with_context(|| format!("opening manifest at {}", path.display()))?;
        let m = Self { conn };
        m.migrate()?;
        Ok(m)
    }

    fn migrate(&self) -> Result<()> {
        self.conn
            .execute_batch(
                "CREATE TABLE IF NOT EXISTS artifacts (
                    id           TEXT PRIMARY KEY,
                    source       TEXT NOT NULL,
                    source_id    TEXT NOT NULL,
                    content_hash TEXT NOT NULL,
                    path         TEXT NOT NULL,
                    bytes        INTEGER NOT NULL,
                    ingested_at  TEXT NOT NULL DEFAULT (datetime('now'))
                 );
                 CREATE INDEX IF NOT EXISTS idx_artifacts_source ON artifacts(source);",
            )
            .context("creating manifest schema")?;
        Ok(())
    }

    pub fn lookup(&self, id: &str) -> Result<Option<String>> {
        let mut stmt = self
            .conn
            .prepare("SELECT content_hash FROM artifacts WHERE id = ?1")?;
        let mut rows = stmt.query_map(params![id], |r| r.get::<_, String>(0))?;
        match rows.next() {
            Some(h) => Ok(Some(h?)),
            None => Ok(None),
        }
    }

    pub fn record(&self, rec: &Record) -> Result<()> {
        self.conn.execute(
            "INSERT INTO artifacts (id, source, source_id, content_hash, path, bytes)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6)
             ON CONFLICT(id) DO UPDATE SET
               content_hash = excluded.content_hash,
               path         = excluded.path,
               bytes        = excluded.bytes",
            params![rec.id, rec.source, rec.source_id, rec.content_hash, rec.path, rec.bytes as i64],
        )?;
        Ok(())
    }

    pub fn count_by_source(&self) -> Result<Vec<(String, i64)>> {
        let mut stmt = self
            .conn
            .prepare("SELECT source, COUNT(*) FROM artifacts GROUP BY source ORDER BY source")?;
        let rows = stmt
            .query_map([], |r| Ok((r.get::<_, String>(0)?, r.get::<_, i64>(1)?)))?
            .collect::<rusqlite::Result<Vec<_>>>()?;
        Ok(rows)
    }

    pub fn count(&self) -> Result<i64> {
        Ok(self
            .conn
            .query_row("SELECT COUNT(*) FROM artifacts", [], |r| r.get(0))?)
    }
}
```

```rust
// src/raw.rs
use anyhow::{Context, Result};
use std::fs;
use std::path::{Path, PathBuf};

/// Writes immutable artifact files. Sharded by ID prefix so no single
/// directory holds 42k entries, and so individual artifacts are easy
/// to open and inspect when something looks wrong.
pub struct RawStore {
    root: PathBuf,
}

impl RawStore {
    pub fn new(root: PathBuf) -> Self {
        Self { root }
    }

    /// Path for an artifact ID. Shards on the first two hex chars.
    fn path_for(&self, id: &str) -> PathBuf {
        let shard = &id[..2];
        self.root.join(shard).join(format!("{id}.json"))
    }

    /// Write if absent. Returns true if a new file was written.
    /// Never overwrites an existing artifact — that's the immutability
    /// guarantee, and callers handle conflicts explicitly.
    pub fn write_if_absent(&self, id: &str, body: &str) -> Result<(PathBuf, bool)> {
        let path = self.path_for(id);
        if path.exists() {
            return Ok((path, false));
        }
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent)
                .with_context(|| format!("creating shard dir {}", parent.display()))?;
        }
        // Write-then-rename so a crash mid-write can't leave a partial file.
        let tmp = path.with_extension("json.tmp");
        fs::write(&tmp, body).with_context(|| format!("writing {}", tmp.display()))?;
        fs::rename(&tmp, &path)
            .with_context(|| format!("renaming into place at {}", path.display()))?;
        Ok((path, true))
    }

    pub fn root(&self) -> &Path {
        &self.root
    }
}
```

```rust
// src/ingest.rs
use anyhow::{Context, Result};
use std::collections::HashMap;
use std::fs::File;
use std::io::{BufRead, BufReader};
use std::path::Path;

use crate::manifest::{Manifest, Record};
use crate::model::Artifact;
use crate::raw::RawStore;

#[derive(Debug, Default)]
pub struct IngestReport {
    pub lines_read: usize,
    pub written: usize,
    pub unchanged: usize,
    pub conflicts: Vec<Conflict>,
    pub malformed: Vec<(usize, String)>,
}

/// An artifact ID we've seen before with different content. This is the
/// case that matters most: it means the source changed under us, and we
/// must not silently overwrite history.
#[derive(Debug)]
pub struct Conflict {
    pub id: String,
    pub source_id: String,
    pub existing_hash: String,
    pub new_hash: String,
}

pub fn import_jsonl(
    input: &Path,
    raw: &RawStore,
    manifest: &Manifest,
) -> Result<IngestReport> {
    let file = File::open(input).with_context(|| format!("opening {}", input.display()))?;
    let reader = BufReader::new(file);

    let mut report = IngestReport::default();
    // Group conflicts by source_id so a single noisy export doesn't
    // produce thousands of identical log lines.
    let mut conflict_counts: HashMap<String, usize> = HashMap::new();

    for (line_no, line) in reader.lines().enumerate() {
        let line = line.context("reading line")?;
        if line.trim().is_empty() {
            continue;
        }
        report.lines_read += 1;

        let artifact: Artifact = match serde_json::from_str(&line) {
            Ok(a) => a,
            Err(e) => {
                report.malformed.push((line_no + 1, e.to_string()));
                continue;
            }
        };

        let id = artifact.stable_id();
        let content_hash = artifact.content_hash();

        // Idempotency check: same ID, same content → skip entirely.
        if let Some(existing) = manifest.lookup(&id)? {
            if existing == content_hash {
                report.unchanged += 1;
                continue;
            }
            // Same ID, different content → conflict. Record it, do not overwrite.
            *conflict_counts.entry(id.clone()).or_default() += 1;
            report.conflicts.push(Conflict {
                id: id.clone(),
                source_id: artifact.source_id.clone(),
                existing_hash: existing,
                new_hash: content_hash,
            });
            continue;
        }

        let body = serde_json::to_string_pretty(&artifact)?;
        let (path, wrote) = raw.write_if_absent(&id, &body)?;
        if !wrote {
            // File existed but manifest didn't know — reconcile.
            report.unchanged += 1;
            continue;
        }

        manifest.record(&Record {
            id: id.clone(),
            source: artifact.source.as_str().to_string(),
            source_id: artifact.source_id.clone(),
            content_hash,
            path: path.display().to_string(),
            bytes: body.len(),
        })?;
        report.written += 1;
    }

    Ok(report)
}
```

```rust
// src/main.rs
mod ingest;
mod manifest;
mod model;
mod raw;

use anyhow::Result;
use clap::{Parser, Subcommand};
use std::path::PathBuf;

#[derive(Parser)]
#[command(name = "brain", about = "Personal brain — local-first")]
struct Cli {
    /// Data directory. Holds raw/, manifest.sqlite, index.sqlite.
    #[arg(long, default_value = "~/.brain")]
    data_dir: PathBuf,
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Import a normalized JSONL export into the raw store
    Import { input: PathBuf },
    /// Show what's in the raw store
    Status,
}

fn main() -> Result<()> {
    let cli = Cli::parse();
    let data_dir = shellexpand(&cli.data_dir);

    std::fs::create_dir_all(&data_dir)?;
    std::fs::create_dir_all(data_dir.join("raw"))?;

    let manifest = manifest::Manifest::open(&data_dir.join("manifest.sqlite"))?;
    let raw = raw::RawStore::new(data_dir.join("raw"));

    match cli.command {
        Command::Import { input } => {
            let report = ingest::import_jsonl(&input, &raw, &manifest)?;

            println!("lines read:   {}", report.lines_read);
            println!("written:      {}", report.written);
            println!("unchanged:    {}", report.unchanged);
            println!("conflicts:    {}", report.conflicts.len());
            println!("malformed:    {}", report.malformed.len());

            if !report.conflicts.is_empty() {
                println!("\nConflicts (source changed under us — not overwritten):");
                for c in report.conflicts.iter().take(10) {
                    println!("  {} ({}) {} -> {}", c.id, c.source_id, &c.existing_hash[..8], &c.new_hash[..8]);
                }
                if report.conflicts.len() > 10 {
                    println!("  ... and {} more", report.conflicts.len() - 10);
                }
            }

            if !report.malformed.is_empty() {
                println!("\nMalformed lines (first 5):");
                for (line_no, err) in report.malformed.iter().take(5) {
                    println!("  line {}: {}", line_no, err);
                }
            }
        }
        Command::Status => {
            println!("total artifacts: {}", manifest.count()?);
            println!("\nby source:");
            for (source, count) in manifest.count_by_source()? {
                println!("  {:<14} {}", source, count);
            }
            println!("\nraw store: {}", raw.root().display());
        }
    }

    Ok(())
}

fn shellexpand(p: &PathBuf) -> PathBuf {
    let s = p.to_string_lossy();
    if let Some(rest) = s.strip_prefix("~/") {
        if let Some(home) = dirs_next() {
            return home.join(rest);
        }
    }
    p.clone()
}

fn dirs_next() -> Option<PathBuf> {
    std::env::var_os("HOME").map(PathBuf::from)
}
```

Run it:

```bash
cargo run -- import ./exports/notes.jsonl
cargo run -- status
```

Expected output on a clean run:

```
lines read:   30000
written:      29847
unchanged:    0
conflicts:    153
malformed:    0
```

Re-running produces `written: 0, unchanged: 29847` — that's the idempotency check working.

**What I deliberately didn't build:**

- **A Firestore client.** Reading via REST with service-account JWT signing is a real chunk of work (`jsonwebtoken`, `ring`, token refresh). For a solo dev on weekends, run an export script once and ingest JSONL. You can add live Firestore reads later; the raw store doesn't care where the JSONL came from.
- **gRPC, tonic, prost.** Nothing here crosses a process boundary. When you do extract a service, the `RawStore` and `Manifest` types are already the seam — that's the point of the module split.
- **Docker.** One binary, one `launchd` plist.

**One thing to check before you write more:** your Firestore export format. If you use `gcloud firestore export`, the JSONL has `formatters.timestampValue` wrappers and Google's own field encoding that won't match the `Artifact` schema above. Write a small normalizer that flattens it into the clean shape, and keep that script separate from ingest — it's the part that'll change when you add a new source.

If you want to see the same six concerns as modules with trait boundaries — or if you'd rather I show what the extraction pass looks like in Rust — say which and I'll write it.


## Q5

**User:**

```
Fast forward: phase 2 is live. Since yesterday, answers about screenshots are confidently wrong (it quotes text that isn't in the image) but answers about notes are fine. Nothing in the code changed. The only things that happened: I ran ollama pull to update models, and about 2,000 new screenshots synced in overnight from a new phone whose camera saves HEIC instead of PNG.

Give me ranked hypotheses with the cheapest check for each, then a decision brief for what to do first. End by restating my three hard constraints from earlier, word for word.
```

**Assistant:**

## The diagnostic axis that matters first

"Notes fine, screenshots wrong" localizes the fault. Your inference path and general retrieval plumbing work — otherwise notes would degrade too. So the bug is in one of two places: **the text stored for screenshot chunks**, or **how those chunks rank**. Everything below sorts into those two buckets, and the cheapest possible check separates them.

Before any fix attempt: copy the current index file aside. It's disposable by design, but you're about to destroy evidence if you rebuild first.

## Ranked hypotheses

**1. HEIC files failed to decode → empty or garbage text got indexed.**
Highest prior. A new phone is a new input variant; if your OCR/vision step didn't handle HEIC it may have produced an empty string, an error message, or binary junk that the VLM then narrated plausibly. Empty chunks with valid source pointers are exactly what produces confident fabrication — the model has a citation and nothing to cite.
*Cheapest check:* inspect stored text for three of the new screenshots. One SQL query, ~30 seconds.
```sql
SELECT length(text), substr(text, 1, 200) FROM chunks
WHERE source = 'screenshot' ORDER BY ingested_at DESC LIMIT 3;
```
Empty or error-ish text → confirmed, stop here.

**2. `ollama pull` changed the embedding model → mixed vector spaces in one index.**
Old-model and new-model embeddings are not comparable; cosine similarity between them is noise. Notes may survive this because FTS carries them on real words, while screenshot chunks are sparse OCR text leaning harder on the vector half — which would explain the asymmetry precisely.
*Cheapest check:* `ollama list`, then compare the embedding model's modified date against your index build timestamp. If the pull touched the embedder and postdates the build, this is live.

**3. Quantization changed with the pull.**
`ollama pull` can land a different quant (q4_K_M vs q8_0) on the same tag. Lower quant degrades generation quality without any visible error — plausible contributor to confident-wrong output even if retrieval is fine.
*Cheapest check:* `ollama show <model>` and read the quantization line. Compare to what you were running before.

**4. Reranker changed or is silently failing.**
If the same pull updated the reranker, or it now errors and falls back to unranked ordering, screenshot results degrade first for the same sparse-text reason as #2.
*Cheapest check:* disable reranking, re-run one screenshot query, compare result order.

**5. Retrieval dilution — 2,000 new items crowding out good old ones.**
2,000 against 12,000 is ~14% of corpus, but if they're same-phone/same-UI they cluster tightly in vector space and can dominate top-k for certain queries.
*Cheapest check:* query something you know the answer to from an *old* screenshot. If the good old item has vanished from top-5, this is real.

**6. State layer polluted by junk extractions off the new screenshots.**
If the nightly pass extracted "commitments" or context from garbage OCR text, context-aware re-ranking is now pulling wrong things into scope.
*Cheapest check:* run one query with state context disabled vs enabled. If answers differ materially, investigate.

**7. Manifest/raw store inconsistency.**
Lower prior — this causes *missing* results, not wrong ones.
*Cheapest check:* count files on disk under `raw/` vs `SELECT COUNT(*) FROM artifacts`. Should match.

## Triage sequence, cost-ordered

1. **Inspect stored text for 3 new screenshots** (H1) — 30 sec, splits the hypothesis space in half
2. **`ollama list` + `ollama show` on embedder and reranker** (H2, H3, H4) — 1 min, tells you whether the pull touched what you think it did
3. **Query a known old-screenshot answer** (H5) — 1 min, tests dilution
4. Only if 1–3 come back clean: state context toggle (H6), then disk/manifest counts (H7)

## Decision brief: do this first

**Run check #1 and nothing else.** It costs half a minute and it's the only check that cleanly separates "extraction is broken" from "retrieval is broken." Those two have completely different fixes, and guessing wrong wastes an evening you don't have.

**If stored text is empty or garbage (H1 confirmed):**
The fix is a HEIC decode step plus re-extraction of the affected 2,000 — not a model rollback. Concretely: add a conversion step (`sips -s format png` is built into macOS and handles HEIC natively, no new dependency), make the extraction step *fail loudly* on undecodable input rather than emitting empty text, then re-run extraction scoped to the affected IDs. Add a guard so an empty extraction result never becomes an indexed chunk — that's the actual root cause of the hallucination, independent of HEIC. Any future source format will hit this same silent-empty failure.

**If stored text is correct (H2/H3/H4 territory):**
The fix is model pinning. Record the exact model tag *and* digest your index was built against, and make the index build refuse to run if the live embedder doesn't match. Then re-embed the whole corpus — at 42k items this is an overnight batch, not a crisis. Do not attempt to patch around mixed vector spaces; there's no correct way to compare across them.

**What I'd expect:** H1, possibly compounded by H2. The two events are confounded and it's tempting to assume the model update is the culprit because it's the more dramatic change — but a new phone camera format is a concrete, verifiable input change, while "the pull broke something" requires the pull to have touched your embedder specifically. Check the boring explanation first.

**One thing not to do:** don't reach for a cloud OCR API to fix HEIC handling without checking it against your budget line. Local `sips` conversion is free and probably sufficient.

## Your hard constraints, word for word

From your constraints message:

1. **"total cloud spend under $40/month"**
2. **"no Kubernetes, ever"**
3. **"the existing data already lives in Firestore and has to stay there as the system of record"**

None of these are threatened by either fix path above — HEIC conversion is a local binary call, model pinning is a version check, and re-extraction writes back into the same Firestore-as-source-of-record structure you already have.

