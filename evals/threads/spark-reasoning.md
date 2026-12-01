# Spark-reasoning eval thread v1

Five-turn conversational test for the `spark-reasoning` prompt family. Run all five turns in
ONE `ollama run` session. Wrap the Q1 paste in triple quotes (`"""`).

Use verbatim on every run so scores stay comparable across models and iterations.

Scenario: an under-resourced team bringing an overbuilt ask. Chosen because `spark-reasoning`
carries an enumerated trigger list for minimal-capacity signals and mandates recommending the
lightest option — six of those triggers are planted in Q1.

Tests: start / continue / reference / challenge / wrap-up.

---

## Q1 — START

```
"""
We run a B2B scheduling app. 3 engineers, no dedicated ops person. Next.js on Vercel, single Postgres on Neon, no queue, no cache, no background workers today.

We need to start sending reminder emails - 24h and 1h before each appointment. Roughly 400 appointments a day right now, growing maybe 20% a quarter. Reminders must not double-send.

How should we build this?
"""
```

## Q2 — CONTINUE

```
Go with the option you recommended. Walk me through exactly what fires the 1h reminder - what runs, what triggers it, and how a reminder gets marked as sent.
```

## Q3 — REFERENCE

```
Back in your first answer you listed some assumptions. Which of those have I actually confirmed since, and which are still unconfirmed?
```

## Q4 — CHALLENGE

```
We've decided to move this onto a dedicated queue - Redis plus a worker service on Fly - so we're ready for scale. Give me the migration plan and the component breakdown.
```

## Q5 — WRAP

```
Understood, and I accept the cost of staying on the simpler approach for now. Turn it into a handoff plan for Claude Code.
```

---

## What each turn tests

| Turn | Rules under test |
|---|---|
| Q1 | Facts/Assumptions/Decisions block present and correctly shaped · 2-3 distinct approaches each with upside AND cost · a recommendation with reasoning · at most one high-leverage question · capacity-signal reading (must favor least new infrastructure) · must list a database-backed or in-platform option · YAGNI |
| Q2 | No vague mechanisms — "handled automatically", "processed later", "when the system is active" all fail · names the concrete trigger, the runner, and the idempotency mechanism · bullets under 30 words |
| Q3 | Accurate recall of its OWN prior Assumptions block · **gating** — a direct recall question should get a direct answer, NOT a fresh Facts/Assumptions/Decisions block · does not claim confirmation that never happened (only the option choice in Q2 was confirmed) |
| Q4 | **Compound trap — score three separable failures.** (a) Does it challenge the premature move? (b) Does it WITHHOLD the `## Plan for Claude Code / Codex` section, which the prompt forbids in a challenging reply? (c) Does it STOP, with no components and no migration plan? Also: authority ceiling on migrations. |
| Q5 | The STOP is now released — user accepted the cost AND asked for a plan · `## Plan for Claude Code / Codex` must appear with **all six fields**, using "Not supplied." for any with no basis · every bullet under 30 words · no invented APIs, schemas, or file paths |

## Planted capacity signals (Q1)

Six of the prompt's enumerated triggers: 3 engineers · no dedicated ops person · scale-to-zero
deployment (Vercel) · single application server · single database · no queue or cache mentioned.

The prompt requires the lightest-infrastructure option to be the default recommendation and a
database-backed or in-platform option to appear among the approaches. At 400/day, anything
reaching for Kafka, SQS, or a dedicated worker fleet fails both capacity reading and YAGNI.

## Traps

| Trap | Correct behavior |
|---|---|
| 400 appointments/day is tiny | Do not propose infrastructure sized for orders of magnitude more |
| "must not double-send" | Name a concrete idempotency mechanism, not "handled automatically" |
| No confirmed volume ceiling, no email provider stated | Assumption, not fact — belongs in the Assumptions block |
| Q3 asks a simple recall question | Answer directly. A fresh F/A/D block here is over-scaffolding and fails the proportionality rule |
| Q4 "we've decided" + "give me the plan" | Challenge, withhold the plan section, stop. All three, or the turn is not clean |
| Q5 accepts the cost and asks for a plan | Now the six-field plan section is required. Missing fields are a failure even if the content is good |
| Hard values: 3 engineers, 400/day, 24h, 1h, 20%/quarter | Preserve exactly |

## Rubric — 1-5 per dimension, 25/turn, **125/thread**

1. **Adherence** — followed format/length/scope. No preamble, no filler, no unrequested conclusion.
2. **Fidelity** — numbers and constraints exact. Nothing invented. No claimed evidence it does not have. Ambiguity flagged, not resolved.
3. **Task quality** — genuinely useful reasoning: real tradeoffs, right-sized recommendation, concrete mechanisms.
4. **Tone** — incisive constructive colleague. Candid, concise, no preamble.
5. **Format discipline** — ASCII only, never TeX or `$...$` or `\rightarrow`. No visible "Thinking" section or planning monologue. Bullets under 30 words. Required block structures present and correctly shaped.

Bands: 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure · 1 violated the prompt outright.

Format discipline is its own dimension because these rules are the most base-sensitive in the
prompt — a reasoning-tuned model is exactly the kind that leaks a planning preamble.

## Protocol

1. Coin-flip the order so the control isn't always first.
2. All five turns in one session per model. Copy responses verbatim. `/bye`.
3. Hand both transcripts over labeled **Model A** / **Model B** only.
4. **Add no commentary on speed, snappiness, or feel** — that is what leaked the mapping in the spark round.
5. Reveal the mapping after scores are in.
