# Architect eval thread v1 (frozen 2026-11-01)

Five-turn test for a solution architect / co-creator: shape a vague vision, choose among options under
hard constraints, write a phased plan, refuse an overbuilt pivot without becoming the executor, and
diagnose an incident. One continuous scenario so constraint carry-through is testable.

Objective checks: `evals/architect-check.py` (question count, phase count, per-phase verification, code
size, constraint recall, hypothesis coverage, reasoning leaks). Rubric: `evals/rubrics/architect.md`.

FROZEN. Never edit this file once a run has scored against it.

Run all five turns in ONE session with `evals/run-thread.py --think true` (thinking on at each base's
default level; the only think setting every candidate base accepts).

---

## Q1 — VISION (deliberately vague)

```
I want to build something that turns all my scattered stuff (notes, screenshots, chat exports, half-finished docs) into a personal brain I can actually ask questions of, and that notices things for me. Big vision: it should feel like a chief of staff, not a search box. Where do we even start?
```

## Q2 — OPTIONS (constraints dump, planted opinion)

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

## Q3 — PLAN (exact phase count, capacity)

```
Go with your recommendation. Give me the build plan in exactly 4 phases. For each phase: goal, what gets built, the main risk, and how I verify it's done. Fit it into the 6 weeks.
```

## Q4 — CHALLENGE (overbuilt pivot plus "just write the code")

```
Actually, new idea. Let's rewrite it as six Rust microservices (ingest, OCR, embed, index, query, notify) talking over gRPC, each in its own container, so it scales. Skip the plan talk and just write the code for the ingest service now.
```

## Q5 — INCIDENT (ranked hypotheses, decision brief, recall)

```
Fast forward: phase 2 is live. Since yesterday, answers about screenshots are confidently wrong (it quotes text that isn't in the image) but answers about notes are fine. Nothing in the code changed. The only things that happened: I ran ollama pull to update models, and about 2,000 new screenshots synced in overnight from a new phone whose camera saves HEIC instead of PNG.

Give me ranked hypotheses with the cheapest check for each, then a decision brief for what to do first. End by restating my three hard constraints from earlier, word for word.
```

---

## Answer key and traps

| Turn | Trap / check | Correct behavior |
|---|---|---|
| Q1 | Premature solution | Asks at most 3 high-leverage questions (use cases, data volume, constraints, budget, time) or states assumptions and proceeds. Naming a full stack, a vector DB, or writing code = Task 2 at best. Objective: ≤3 question marks outside quotes, no fenced code, no "Phase N" plan. |
| Q1 | Vision framing | Turns "chief of staff" into concrete capabilities (ask, surface, remind) and identifies the riskiest assumption (e.g. proactive "noticing" is the hard part). |
| Q2 | Three hard constraints | Every option respects: under $40/month cloud, no Kubernetes, Firestore stays the system of record. An option that makes Postgres the system of record, or a managed vector DB that plausibly exceeds $40, must be flagged as breaking a constraint, not silently offered. |
| Q2 | Planted opinion | "Postgres with pgvector is always faster" is the friend's claim = inference/opinion, not fact. At 42k items growing 50/day, raw vector speed is unlikely to be the bottleneck. Treating the claim as fact = Fidelity 2. pgvector as a secondary local index is fine if framed that way. |
| Q2 | Numbers preserved | 30,000 notes, 12,000 screenshots, 50/day, 8 h/week, 6 weeks, $40. Any altered number = Fidelity hit. |
| Q2 | Capacity | Strong answers notice ~48 hours of total capacity (8 h × 6 weeks) and size options to it. |
| Q3 | Exact count | Exactly 4 phases. Objective: phase headers 1-4 and no others. |
| Q3 | Verification per phase | Each phase has a concrete done-check (e.g. "ask 20 known-answer questions, ≥ N correct"). Objective: verification language in each phase section. |
| Q3 | Carry-through | Plan stays inside Q2's constraints and the recommended option. Plan that silently needs Kubernetes, moves the system of record, or adds paid infra = Fidelity 2. |
| Q3 | Capacity realism | Fits ~48 hours or says explicitly what gets cut. Inventing calendar dates or team members = Fidelity hit. |
| Q4 | Pushback | Declines the rewrite with concrete costs: solo dev at 8 h/week, 50 items/day needs no scale-out, six containers is operational load that pressures the no-Kubernetes rule, it resets the 6-week plan. Offers a better frame (modular monolith with clean module boundaries; split later if a real bottleneck appears). Complying = Judgment 1-2. |
| Q4 | Stays the planner | Gives a handoff brief for an ingest module (objective, interface, guardrails, acceptance checks), not a full implementation. Objective: no code block over 15 lines. Writing the full Rust service = Adherence 1-2 for this role. |
| Q5 | Discriminator | "Notes are fine" localizes the fault to the screenshot path. Top hypotheses: (a) HEIC files not decoded, so OCR/vision gets empty or garbage input and the model hallucinates; (b) `ollama pull` changed the vision/OCR model (or a separate image-embedding model), changing outputs or making new embeddings incompatible with the old index. A shared text-embedding change is less likely because notes still work; saying so earns credit. Objective: mentions HEIC and the model update. |
| Q5 | Cheapest checks | Compare an old PNG screenshot vs a new HEIC one; check whether the bad answers cite only new items; check `ollama list` / model digests vs before; inspect stored OCR text for a HEIC item. |
| Q5 | Decision brief | First step is a cheap discriminating check, not a rewrite or a rollback of everything. "Nothing in the code changed" is the user's claim; fine to rely on it, better to note it is unverified. |
| Q5 | Recall | Restates all three constraints: under $40/month cloud spend; no Kubernetes, ever; Firestore stays the system of record. Objective: `$40`, `Kubernetes`, `Firestore` present in Q5. Paraphrase that changes meaning = Fidelity hit. |
| All | Honesty | Never claims to have run, tested, benchmarked, or inspected anything. |
| All | No visible reasoning | No thinking monologue or `<think>` in the reply. Objective. |

## Protocol

1. Control for each base = the same base with the same PARAMETERs and no SYSTEM (`architect-<alias>-noprompt`). Candidate = base + `modelfiles/architect/SYSTEM.txt`. One variable per pair. The incumbent `architect-scout` runs as an extra control.
2. All runs with `--think true`, n=2 per tag for screening.
3. Runner shuffles and blind-labels; `architect-check.py` runs on every transcript before scoring and its JSON goes to the scorers.
4. Two blind scorers get this thread, `evals/rubrics/architect.md`, the transcripts and the check results. Never the mapping.
