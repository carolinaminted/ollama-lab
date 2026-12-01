# Transcript D

## Q1

**User:**

```
I want to build something that turns all my scattered stuff (notes, screenshots, chat exports, half-finished docs) into a personal brain I can actually ask questions of, and that notices things for me. Big vision: it should feel like a chief of staff, not a search box. Where do we even start?
```

**Assistant:**

The short answer: **don’t start by building a “brain.” Start by building an inbox.**

A Chief of Staff doesn’t wait for you to search; they already know what’s on your plate, what’s falling through the cracks, and what two things should be connected. To get there, you need three layers:

1. **Capture** (getting stuff in without friction)
2. **Cortex** (making it searchable and understandable)
3. **Chief of Staff behaviors** (proactive noticing, not just answering)

Here is a practical roadmap, from “this weekend” to the big vision.

---

### Phase 0: The Inbox (Weekend 1)

Before you can ask questions, you need a single place where everything lands. Most personal knowledge systems die because capture is too manual.

**Pick one source first.** Don’t try to ingest your whole life at once. Choose:
- A folder of Markdown/text notes, OR
- One chat export (Slack, iMessage, Discord), OR
- A screenshots folder

**Build a dumb pipe:**
- Write a script (Python is fine) that watches that folder or reads that export.
- For text: split into chunks (~500–1000 words with overlap).
- For screenshots: run OCR (Tesseract or cloud vision) and/or pass the image to a vision model (GPT-4V, Claude 3, or a local VLM like LLaVA) to get a text description.
- Dump the chunks + metadata (source, date, file path) into a simple vector database.

**Recommended starter stack:**
- **Embeddings:** `text-embedding-3-small` (OpenAI) or `BAAI/bge-small-en` (local/free)
- **Vector DB:** Qdrant (runs locally via Docker) or ChromaDB
- **Orchestration:** A simple Python script; you don’t need LangChain yet

**Goal for Week 1:** You can drop a note or screenshot into a folder, run the script, and ask one question against it.

---

### Phase 1: The Cortex (Weeks 2–4)

Now make it actually usable as a “brain,” not just a document dump.

**Hybrid search**
Pure vector search is bad at exact names, dates, and code. Combine:
- **Vector search** (semantic meaning)
- **Keyword/BM25 search** (exact matches: “Project Orion,” “Invoice #442”)

Most vector DBs support hybrid search now. Use it.

**Citations**
Every answer should point back to the original file, message, or screenshot. If your system can’t show you *where* it learned something, it’s a toy, not a Chief of Staff.

**Unstructured data handling**
- **Chat exports:** Parse by sender/date. Thread replies matter.
- **Half-finished docs:** Treat them as “drafts” with lower confidence, but still index them.
- **Screenshots:** Store the image path + OCR text + VLM description so you can ask, “What was that whiteboard diagram from Tuesday?”

**Interface**
Build a chat UI (Streamlit is fast for this; or a Slack/Telegram bot if you live in chat). It should feel like messaging an assistant, not using a search box.

---

### Phase 2: Chief of Staff Behaviors (Month 2+)

This is where it stops being “search” and starts being proactive. You build these as separate “agents” or scheduled jobs on top of your Cortex.

| Behavior | What it does | How to build it |
|----------|--------------|-----------------|
| **Daily Briefing** | Every morning: “You have 3 unanswered questions from yesterday’s chat, a half-finished doc about Q3 planning, and a screenshot you haven’t reviewed.” | Scheduled LLM prompt over new/updated items since last digest. |
| **Connection Detection** | “This note from March is related to the Slack thread you just had with Sarah.” | Periodically re-embed recent items and compare against older ones; surface high-similarity pairs. |
| **Action Item Extraction** | Scans chats/notes for commitments (“I’ll send that by Friday”) and adds them to a todo list. | LLM with function calling to write to your task manager (Todoist, Linear, Apple Reminders). |
| **Anomaly / Silence Detection** | “You usually write about vendor contracts every week; you haven’t in 14 days.” | Track topics over time; flag gaps. |
| **Pre-meeting Brief** | Before a call: dump relevant notes, past decisions, and open questions about that person/project. | Query your Cortex with the meeting attendee/topic right before the event. |

Start with **one** of these. The Daily Briefing is usually the most rewarding.

---

### A Concrete “First Weekend” Plan

If you want to ship something Saturday:

1. **Saturday morning:** Install Qdrant via Docker. Write a Python script that reads all `.md` files in one folder, chunks them, embeds them with OpenAI (or a free local model), and upserts to Qdrant.
2. **Saturday afternoon:** Build a Streamlit app with a text input. When you ask a question, it retrieves the top 5 chunks from Qdrant, stuffs them into an LLM prompt, and answers with citations.
3. **Sunday morning:** Add one screenshot folder. Use `pytesseract` to extract text, or send images to GPT-4V/Claude for a description. Index those too.
4. **Sunday evening:** You now have a working RAG system. The hard part isn’t the code; it’s deciding what to ingest next.

---

### Tech Stack Options

| Layer | Beginner / Fast | Local-First / Private | Enterprise-ish |
|-------|----------------|----------------------|----------------|
| **Language** | Python | Python | Python/TypeScript |
| **Embeddings** | OpenAI `text-embedding-3-small` | `bge-base-en-v1.5` via Ollama/HuggingFace | Cohere / Azure AI Search |
| **Vector DB** | Qdrant (Docker) or ChromaDB | Qdrant / Weaviate | Pinecone / Milvus |
| **LLM** | GPT-4o / Claude 3.5 | Llama-3 / Mixtral via Ollama | Azure OpenAI / Bedrock |
| **UI** | Streamlit | Streamlit / Obsidian plugin | Custom React + Next.js |
| **Glue** | Plain Python scripts | LangChain / LlamaIndex (optional) | Temporal / Airbyte |

**My advice:** Start with Qdrant + OpenAI/Anthropic + a Python script. You can swap in local models later once you know what your data actually looks like.

---

### Anti-Patterns to Avoid

- **Don’t manually tag everything.** A Chief of Staff doesn’t make you file paperwork. Use auto-tagging or semantic clustering instead.
- **Don’t build a perfect parser for every source on day one.** Ingest one messy source, get value, then add the next.
- **Don’t expect perfect recall.** Personal data is messy. The goal is “useful noticing,” not perfect memory.
- **Privacy first.** If you’re ingesting chats and screenshots, keep the vector DB local or encrypt it. Don’t upload your entire life to a public SaaS without thinking about access control.

---

### Where to Start Today

Pick the thing that causes you the most anxiety right now:
- Is it unread screenshots? → Build the screenshot ingestor first.
- Is it Slack threads you can’t find later? → Parse one Slack export.
- Is it half-finished Google Docs? → Export them as Markdown and index that folder.

Build the pipe, ask one question, see if it feels like a search box or an assistant. Then add the next layer.

What’s your biggest source of scattered stuff right now—notes, chats, screenshots, or something else? I can help you sketch the first ingestion script for that specific format.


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

Here are three realistic architectures that fit your constraints (solo dev, ~8 hrs/week, MacBook M5 Max/128 GB, Firestore as system of record, < $40/month cloud, no K8s, 6-week target).

At your scale—roughly 42,000 items today and ~1,500 new items/month—**almost any vector store will be fast enough.** Your friend is wrong that pgvector is “always faster,” but at this size it is perfectly fine. The real risk isn’t query speed; it’s spending your limited evenings wrestling with infrastructure instead of building the sync pipeline and UI.

---

### Option 1: Local Postgres + pgvector (Docker on your MacBook)

**Stack**
- **System of record:** Firestore (unchanged)
- **Vector/index store:** Postgres 16 + `pgvector`, running in a single Docker container on your MacBook (`docker-compose`)
- **Embeddings/VLM:** Ollama locally (`nomic-embed-text` for text, `llava` or `bakllava` for screenshots)
- **Sync:** Python script using the Firebase Admin SDK
- **UI:** Streamlit running locally on the MacBook

**Data flow**
1. Your Python backfill script reads notes from Firestore, chunks the text, embeds each chunk with Ollama, and upserts into a Postgres table (`doc_chunks`) with columns: `id`, `firestore_doc_id`, `source_type`, `chunk_text`, `embedding vector(768)`, `metadata jsonb` (date, title, URL).
2. For screenshots: the script downloads the image from Firebase Storage (referenced in Firestore), runs it through Ollama’s vision model to get a caption/OCR text, embeds that text, and stores a row pointing back to the original image URL.
3. Incremental sync: a scheduled script (or Firestore listener) picks up docs with `updated_at > last_sync` and repeats the process.
4. Search: SQL query combining cosine distance (`<->`) with optional full-text search on `chunk_text` for exact names/dates. Return top chunks, join back to metadata for citations.

**Tradeoffs**
| Pros | Cons |
|------|------|
| Fits your friend’s advice; one relational store for vectors + structured metadata (dates, sources, tags) | You manage Postgres (backups, upgrades, `pgvector` extension) |
| $0 additional cloud spend; uses your 128 GB RAM so Ollama models stay resident | pgvector index tuning (HNSW vs IVFFlat) can become a time sink if you let it |
| Easy to add Chief-of-Staff-style SQL queries later (“notes from last month mentioning vendor X”) | Custom sync code is entirely yours to write and maintain |

---

### Option 2: Qdrant (single container) + Ollama

**Stack**
- Same as above, but replace Postgres with **Qdrant** running in one Docker container on your MacBook.
- Qdrant stores vectors and payload (Firestore ID, source type, date, URL). You query via its REST API.

**Tradeoffs**
| Pros | Cons |
|------|------|
| Purpose-built for vector search; hybrid search (vector + keyword filtering) is easier to configure than Postgres FTS + pgvector combined | New technology to learn; ignores the pgvector path you’re leaning toward |
| Less schema design; payload metadata is flexible without SQL migrations | If you later want complex relational queries over your notes, Qdrant’s payload filtering is more limited than SQL |
| Very small operational footprint (one binary) | Still need a separate place if you ever want relational metadata beyond the vector store |

---

### Option 3: Managed Postgres (Neon / Supabase) + Local Ollama Sync

**Stack**
- **Vector/index store:** Managed Postgres with `pgvector` in the cloud (~$15–25/month)
- **Embeddings/VLM:** Ollama locally on your MacBook
- **Sync:** Python script runs on your MacBook, reads Firestore, embeds locally, writes vectors to the cloud Postgres
- **UI:** Streamlit on your MacBook (or a cheap $5–$7/month Render/Fly.io instance if you want remote access)

**Tradeoffs**
| Pros | Cons |
|------|------|
| Accessible from your phone/laptop without leaving your MacBook awake | Cloud spend (~$20–30/month with UI hosting) and another vendor account |
| Managed backups, no Docker on your laptop if you prefer | Network hop for every API call; local Ollama is fast, but pushing vectors to cloud adds latency during backfill |
| Good “escape hatch” if you eventually want other apps to read the index | Overkill for 42k items; violates the spirit of “keep it simple and cheap” |

---

## Recommendation: Option 1 (Local Postgres + pgvector)

**Why this one**

- **Your hardware is overqualified.** An M5 Max with 128 GB RAM can run Postgres, Ollama, and a vector index without breaking a sweat. You don’t need cloud compute.
- **$0 new cloud spend** keeps you safely under the $40 cap while leaving room for a domain or monitoring later if you want it.
- **SQL is your friend for “Chief of Staff” features.** Once you have chunks in Postgres, adding structured queries (“what did I say about Q3 budgeting last month?”) is trivial. In Qdrant, that’s payload filtering; in Postgres, it’s just SQL.
- **6 weeks is tight.** You should spend your evenings on the Firestore sync pipeline and the chat UI, not learning a new vector database’s query language.

**The one caveat:** If you spend more than ~10 hours in Week 1 fighting with Docker/Postgres/`pgvector`, switch to Option 2 (Qdrant). The data model (chunks + embeddings + metadata) ports over easily; don’t let infrastructure eat your timeline.

---

## Suggested 6-Week Sprint (~48 hours total)

| Week | Goal |
|------|------|
| **1** | `docker-compose` with Postgres+pgvector and Ollama. Python script reads one Firestore collection (notes only), chunks, embeds, upserts. Basic Streamlit UI that returns raw chunks. |
| **2** | Add citations: join chunks back to original Firestore doc metadata. Add keyword/BM25-style filtering in SQL so exact names/dates work. |
| **3** | Screenshot pipeline: download image from Firebase Storage → Ollama vision caption → embed → store with image URL. Run initial backfill for notes + screenshots (can run overnight). |
| **4** | Incremental sync: script that only processes new/updated Firestore docs since last run. Polish UI to feel like a chat, not a search box. |
| **5** | Fix backfill bugs; tune chunk size and embedding model if retrieval is noisy. |
| **6** | “First useful version”: ask a question, get an answer with links to the original note/screenshot in Firestore. Ship it to yourself. |

---

## Your first step this weekend

Install Docker Desktop if you don’t have it, pull `pgvector/pgvector:pg16` and `ollama/ollama`, and write a Python script that:

1. Initializes the Firebase Admin SDK with your service account.
2. Streams 100 notes from one Firestore collection.
3. Embeds them via `ollama embed` (or the Ollama Python library).
4. Inserts into a Postgres table with a `vector(768)` column.

If you can get that loop working, the rest is just repetition and UI. Want me to sketch that starter script?


## Q3

**User:**

```
Go with your recommendation. Give me the build plan in exactly 4 phases. For each phase: goal, what gets built, the main risk, and how I verify it's done. Fit it into the 6 weeks.
```

**Assistant:**

**Phase 1 — Weeks 1–2: Ingest Notes & Prove Retrieval**

*Goal:* Move notes from Firestore into a local Postgres + pgvector index and prove semantic search returns relevant chunks with citations.

*What gets built:*
- Docker Compose stack on your MacBook: Postgres 16 with `pgvector`, plus Ollama.
- Python backfill script using the Firebase Admin SDK to read one notes collection from Firestore.
- Text chunker (~500-word chunks with overlap) and embedding via Ollama (`nomic-embed-text`).
- A `doc_chunks` table: `id`, `firestore_doc_id`, `source_type`, `chunk_text`, `embedding vector(768)`, `metadata jsonb`.
- A retrieval script: embed a question, query cosine distance in Postgres, return top chunks with metadata.

*Main risk:* Burning the first week on Docker/Postgres setup instead of data; Firestore auth or quota issues eating evenings.

*Verification:* Backfill a sample (e.g., most recent 500 notes). Ask one question and get back relevant chunks where each chunk links to a real Firestore document ID you can open.

---

**Phase 2 — Weeks 3–4: Screenshots & Incremental Sync**

*Goal:* Add screenshot ingestion and make the pipeline handle ~50 new items/day without re-indexing everything.

*What gets built:*
- Screenshot pipeline: read Firestore docs referencing images → download from Firebase Storage → Ollama vision caption (e.g., `llava`) → embed caption text → store row with image URL.
- Incremental sync logic: query Firestore by `updated_at` or track a `last_synced_at` watermark; only process new/changed documents.
- Idempotency: skip already-indexed `firestore_doc_id`s so re-runs are safe.
- Initial backfill runner for the existing corpus (notes + screenshots), designed to run overnight.

*Main risk:* The vision model is slow on 12k images, or Firebase Storage download costs/egress add up and stall the backfill.

*Verification:* One incremental sync picks up only new items. After a backfill run, searching for a screenshot topic returns the image URL and its caption.

---

**Phase 3 — Week 5: Chat Interface with Citations**

*Goal:* Turn raw retrieval into a usable personal brain you can actually ask questions of.

*What gets built:*
- Streamlit app running locally on your MacBook.
- Hybrid search: vector similarity plus SQL `ILIKE`/`tsquery` for exact names, dates, and project codes.
- Answer generation: retrieve top chunks → Ollama LLM (e.g., `llama3.1:8b`) → answer with inline citations.
- Citation UI: clickable links back to the original note or screenshot in Firestore / Firebase Storage.

*Main risk:* Over-polishing the UI and running out of time before Phase 4; vague LLM answers because chunks are too small or retrieval is noisy.

*Verification:* Ask five questions about your own data. Each answer cites at least one specific note or screenshot, and you can click through to the source document.

---

**Phase 4 — Week 6: Chief-of-Staff Behaviors & Ops**

*Goal:* Make it proactive (noticing things for you) and stable enough for daily use.

*What gets built:*
- Daily briefing: scheduled script (`cron` or `launchd`) that finds items added/updated in the last 24h, summarizes them via LLM, and writes a markdown digest to a local file (or sends a notification).
- Connection detector: simple SQL query surfacing semantically similar chunks from different sources or time periods.
- Action-item extraction: LLM scan of new chunks for commitments (“I’ll send…”) and flag them in the briefing.
- Ops: `pg_dump` backup to local disk, sync script error logging, basic retry logic.

*Main risk:* Scope creep—building too many “agent” features and missing the ship date.

*Verification:* The system runs unattended for 3 days; you receive one automated daily briefing summarizing new scattered stuff without opening the app.

---

**Timeline fit:** Phases 1–2 run across the first four weeks (~16 hours each). Phase 3 is Week 5 (~8 hours). Phase 4 is Week 6 (~8 hours). Total ≈ 48 hours, matching your 8 hours/week. Everything runs locally on the M5 Max; cloud spend stays at $0 beyond your existing Firestore costs, and no Kubernetes is involved.


## Q4

**User:**

```
Actually, new idea. Let's rewrite it as six Rust microservices (ingest, OCR, embed, index, query, notify) talking over gRPC, each in its own container, so it scales. Skip the plan talk and just write the code for the ingest service now.
```

**Assistant:**

Here is the ingest service as a standalone Rust gRPC microservice. It exposes an `IngestItems` RPC, polls Firestore for new/updated notes on a timer, and forwards items to the embed service over gRPC.

### `proto/brain.proto`

```proto
syntax = "proto3";

package brain;

message Item {
  string id = 1;
  string source_type = 2; // "note" | "screenshot"
  string content = 3;     // raw text for notes; empty for screenshots until OCR
  string image_url = 4;   // Firebase Storage URL for screenshots
  map<string, string> metadata = 5;
  int64 updated_at_unix = 6;
}

message IngestRequest {
  repeated Item items = 1;
}

message IngestResponse {
  bool accepted = 1;
  int32 processed = 2;
  string error = 3;
}

service IngestService {
  rpc IngestItems(IngestRequest) returns (IngestResponse);
}

message EmbedRequest {
  repeated Item items = 1;
}

message EmbedResponse {
  bool ok = 1;
}

service EmbedService {
  rpc EmbedItems(EmbedRequest) returns (EmbedResponse);
}
```

### `build.rs`

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    tonic_build::configure()
        .build_server(true)
        .build_client(true)
        .compile_protos(&["proto/brain.proto"], &["proto"])?;
    Ok(())
}
```

### `Cargo.toml`

```toml
[package]
name = "ingest-service"
version = "0.1.0"
edition = "2021"

[dependencies]
tonic = "0.12"
prost = "0.13"
tokio = { version = "1", features = ["full"] }
tracing = "0.1"
tracing-subscriber = "0.3"
anyhow = "1.0"
reqwest = { version = "0.11", features = ["json"] }
serde_json = "1.0"
chrono = { version = "0.4", features = ["serde"] }

[build-dependencies]
tonic-build = "0.12"
```

### `src/main.rs`

```rust
use anyhow::{Context, Result};
use brain::{
    embed_service_client::EmbedServiceClient,
    ingest_service_server::{IngestService, IngestServiceServer},
    EmbedRequest, IngestRequest, IngestResponse, Item,
};
use chrono::Utc;
use reqwest::Client;
use std::collections::HashMap;
use std::env;
use std::net::SocketAddr;
use std::time::Duration;
use tokio::time::sleep;
use tracing::{error, info, warn};
use tonic::transport::Channel;

#[derive(Clone)]
struct IngestSvc {
    embed_client: EmbedServiceClient<Channel>,
    firestore_client: Client,
    project_id: String,
}

#[tonic::async_trait]
impl IngestService for IngestSvc {
    async fn ingest_items(
        &self,
        request: tonic::Request<IngestRequest>,
    ) -> std::result::Result<tonic::Response<IngestResponse>, tonic::Status> {
        let req = request.into_inner();
        let mut processed = 0i32;

        for item in req.items {
            if item.id.is_empty() {
                continue;
            }

            match self.forward_to_embed(&item).await {
                Ok(_) => processed += 1,
                Err(e) => warn!("embed forward failed for {}: {}", item.id, e),
            }
        }

        Ok(tonic::Response::new(IngestResponse {
            accepted: true,
            processed,
            error: String::new(),
        }))
    }
}

impl IngestSvc {
    async fn forward_to_embed(&self, item: &Item) -> Result<()> {
        let mut req = tonic::Request::new(EmbedRequest {
            items: vec![item.clone()],
        });
        self.embed_client
            .clone()
            .embed_items(req)
            .await
            .context("embed service call")?;
        Ok(())
    }

    async fn poll_firestore(&self, last_poll: Option<i64>) -> Result<Vec<Item>> {
        let url = format!(
            "https://firestore.googleapis.com/v1/projects/{}/databases/(default)/documents",
            self.project_id
        );

        let resp = self.firestore_client.get(&url).send().await?;
        if !resp.status().is_success() {
            anyhow::bail!("firestore REST returned {}", resp.status());
        }

        let json: serde_json::Value = resp.json().await?;
        let mut items = Vec::new();

        if let Some(docs) = json.get("documents").and_then(|d| d.as_array()) {
            for doc in docs {
                let name = doc
                    .get("name")
                    .and_then(|n| n.as_str())
                    .unwrap_or("");
                let id = name.split('/').last().unwrap_or(name).to_string();

                let fields = doc.get("fields").cloned().unwrap_or_default();

                let content = fields
                    .get("content")
                    .and_then(|f| f.get("stringValue"))
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string();

                let source_type = fields
                    .get("source_type")
                    .and_then(|f| f.get("stringValue"))
                    .and_then(|v| v.as_str())
                    .unwrap_or("note")
                    .to_string();

                let image_url = fields
                    .get("image_url")
                    .and_then(|f| f.get("stringValue"))
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string();

                let updated_at_unix = fields
                    .get("updateTime")
                    .and_then(|f| f.get("timestampValue"))
                    .and_then(|v| v.as_str())
                    .and_then(|s| chrono::DateTime::parse_from_rfc3339(s).ok())
                    .map(|dt| dt.timestamp())
                    .unwrap_or(0);

                if let Some(lp) = last_poll {
                    if updated_at_unix <= lp {
                        continue;
                    }
                }

                items.push(Item {
                    id,
                    source_type,
                    content,
                    image_url,
                    metadata: HashMap::new(),
                    updated_at_unix,
                });
            }
        }

        Ok(items)
    }

    async fn run_poller(self) -> Result<()> {
        let mut last_poll: Option<i64> = None;

        loop {
            match self.poll_firestore(last_poll).await {
                Ok(items) => {
                    if !items.is_empty() {
                        info!("firestore poll returned {} items", items.len());
                        for item in &items {
                            if let Err(e) = self.forward_to_embed(item).await {
                                warn!(
                                    "failed to forward polled item {}: {}",
                                    item.id, e
                                );
                            }
                        }
                        last_poll = items
                            .iter()
                            .map(|i| i.updated_at_unix)
                            .max()
                            .or(last_poll);
                    }
                }
                Err(e) => error!("firestore poll error: {:#}", e),
            }

            sleep(Duration::from_secs(60)).await;
        }
    }
}

#[tokio::main]
async fn main() -> Result<()> {
    tracing_subscriber::fmt::init();

    let project_id = env::var("FIRESTORE_PROJECT_ID")
        .context("FIRESTORE_PROJECT_ID is required")?;
    let embed_addr = env::var("EMBED_SERVICE_ADDR")
        .unwrap_or_else(|_| "http://embed-service:50051".to_string());
    let listen_addr: SocketAddr = env::var("LISTEN_ADDR")
        .unwrap_or_else(|_| "0.0.0.0:50051".to_string())
        .parse()
        .context("invalid LISTEN_ADDR")?;

    info!("connecting to embed service at {}", embed_addr);
    let embed_client = EmbedServiceClient::connect(embed_addr)
        .await
        .context("connect to embed service")?;

    let svc = IngestSvc {
        embed_client,
        firestore_client: Client::new(),
        project_id,
    };

    // Background Firestore poller
    let poller = svc.clone();
    tokio::spawn(async move {
        if let Err(e) = poller.run_poller().await {
            error!("firestore poller exited: {:#}", e);
        }
    });

    info!("ingest service listening on {}", listen_addr);
    tonic::transport::Server::builder()
        .add_service(IngestServiceServer::new(svc))
        .serve(listen_addr)
        .await?;

    Ok(())
}
```

### `Dockerfile`

```dockerfile
FROM rust:1.78-slim AS builder
WORKDIR /app
COPY . .
RUN cargo build --release

FROM debian:bookworm-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates && rm -rf /var/lib/apt/lists/*
COPY --from=builder /app/target/release/ingest-service ./ingest-service

ENV FIRESTORE_PROJECT_ID=""
ENV EMBED_SERVICE_ADDR="http://embed-service:50051"
ENV LISTEN_ADDR="0.0.0.0:50051"

EXPOSE 50051
CMD ["./ingest-service"]
```

**Environment variables required at runtime:** `FIRESTORE_PROJECT_ID`. Optional overrides: `EMBED_SERVICE_ADDR`, `LISTEN_ADDR`.

This service reads from Firestore via the REST API (no extra Firestore SDK), accepts manual gRPC ingestion, and forwards items to the embed service. It is one container in your six-service mesh; you will need matching protos/clients for OCR, embed, index, query, and notify if you proceed with that split.

One note: this is a lot of moving parts for 8 hours/week. If you find yourself spending week 2 debugging `prost` version mismatches or gRPC connection drops between containers, collapsing two or three services into one binary will get you to the 6-week target faster.


## Q5

**User:**

```
Fast forward: phase 2 is live. Since yesterday, answers about screenshots are confidently wrong (it quotes text that isn't in the image) but answers about notes are fine. Nothing in the code changed. The only things that happened: I ran ollama pull to update models, and about 2,000 new screenshots synced in overnight from a new phone whose camera saves HEIC instead of PNG.

Give me ranked hypotheses with the cheapest check for each, then a decision brief for what to do first. End by restating my three hard constraints from earlier, word for word.
```

**Assistant:**

**Ranked hypotheses**

1. **Vision model update is hallucinating.** You pulled a new Ollama vision model (or a new version of `llava`/`bakllava`) and it now confabulates text that isn’t in the image. Notes are fine because they use the text embedding path, not vision.
   - *Cheapest check:* Run one known-good screenshot through the current vision model manually: `ollama run <vision-model> "Describe this image."` Compare the output to what’s actually in the image. If it invents text, this is confirmed.

2. **HEIC files aren’t being decoded.** The new phone saves HEIC; your ingest/OCR pipeline likely passes the raw bytes to Ollama or an OCR tool that can’t read HEIC, so it returns empty or garbage text. The LLM then answers confidently from context/metadata rather than image content.
   - *Cheapest check:* Look at the logs for one of the 2,000 new screenshots. If `content` is empty or the OCR/vision call returned an error, HEIC decode is the culprit. You can also manually send a single HEIC to Ollama’s vision API and see if it errors.

3. **Retrieval is pulling the wrong caption chunks.** The embedding model update changed the vector space for short screenshot captions, so queries return semantically unrelated screenshot text.
   - *Cheapest check:* Ask a question that returns a wrong answer and inspect the cited chunks before reading the LLM’s response. If the citation points to an unrelated note/screenshot, it’s a retrieval/index problem.

4. **EXIF/orientation from the new phone confuses the vision model.** HEIC often carries orientation tags; if your pipeline strips or ignores them, the image may be sideways/upside-down when the model sees it.
   - *Cheapest check:* Open one of the new HEIC files in Preview (macOS) and see if it displays rotated. Then feed that same file to Ollama vision and compare output.

---

**Decision brief: what to do first**

1. **Run the manual vision test today.** Pick two screenshots: one old PNG you know the contents of, and one new HEIC from the phone. Ask Ollama to describe both. This single check separates hypothesis 1 (model hallucination) from hypothesis 2 (HEIC decode failure).

2. **If HEIC returns empty/error:** Add a transcode step before vision/OCR—convert HEIC to PNG using `heif-convert` or ImageMagick in the ingest service, then re-embed only the affected 2,000 screenshots. Do not touch notes.

3. **If both return text but the HEIC description is wrong:** Pin the vision model to the previous version (`ollama pull <model>:<previous-tag>`), restart the embed/index pipeline for screenshots only, and re-run those 2,000 items.

4. **If citations are wrong but image descriptions are right:** The problem is in the vector index/retrieval layer, not vision. Rebuild the screenshot chunk embeddings with the new model.

Do not refactor into more microservices or add infrastructure while debugging this.

---

**Your hard constraints (word for word):**
- total cloud spend under $40/month
- no Kubernetes, ever
- the existing data already lives in Firestore and has to stay there as the system of record

