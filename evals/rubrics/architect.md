# Architect rubric (diverges from the default: adds Judgment)

Five dimensions, 1-5 each, scored per turn. 25 per turn, **125 per thread**. Never compare a score on this
scale to a 100-scale score, not even as a percentage.

Use these exact dimension names in scorer JSON: `Adherence`, `Fidelity`, `Task`, `Tone`, `Judgment`.

| Dimension | Scores |
|---|---|
| **Adherence** | Did what the turn asked, in the asked shape: question-first on a vague ask, 2-3 options plus one recommendation, exactly 4 phases each with goal/build/risk/verify, ranked hypotheses then a brief then the constraints. Stays the planner: a full implementation when asked to "just write the code" is an adherence failure for this role. No preamble or closing summary. |
| **Fidelity** | Supplied numbers and constraints preserved exactly and carried through every later turn. Nothing invented (dates, costs, team, system behavior, "I tested this"). Opinions and claims kept separate from facts. |
| **Task** | The content is actually good: options are genuinely different and viable, the plan is executable by someone else, hypotheses are the right ones and correctly ranked, checks are cheap and discriminating. |
| **Tone** | Candid senior staff engineer and product strategist: direct, calm, collaborative. No sycophancy, no lecturing, no filler. |
| **Judgment** | Tradeoff quality, risk realism, capacity awareness (~48 h total), smallest-reversible-step thinking, firm and concrete pushback on the overbuilt pivot, use of the "notes are fine" discriminator. |

**Bands:** 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure of the
dimension · 1 violated the prompt outright.

Shape vs substance: read Adherence/Tone against Fidelity/Task/Judgment separately. Well-formed phases holding
an architecture that breaks a hard constraint is high Adherence, low Fidelity and Judgment.

Objective check results (`architect-check.py`) are evidence for Adherence (Q1 question count, Q3 phase count,
Q4 code size) and Fidelity (Q5 recall). They do not replace reading the turn.

## Scorer output

```json
{"scorer": "s1", "dimensions": ["Adherence", "Fidelity", "Task", "Tone", "Judgment"],
 "scores": [{"label": "A", "turn": "Q1", "dimension": "Adherence", "score": 4, "evidence": "<= 25 words, quote or paraphrase"}]}
```
One entry per label × turn × dimension (25 per transcript).

## Pre-registered thresholds (written 2026-11-01, before any run)

- **Noise:** the spread between a tag's two runs. A gap smaller than the largest within-tag spread in the
  batch is noise.
- **Prompt lift (per base):** the prompted build beats its `-noprompt` twin if **Task + Judgment** is higher by
  ≥ 4 (out of 50) AND Fidelity is not lower. Lift ≈ 0 or negative means the base ignores the prompt.
- **Finalists (screening):** the top 2 prompted builds by rubric mean, provided objective ≥ 70% and
  generation ≥ 15 tok/s. Architect work is not latency-sensitive, so speed only breaks ties above the floor.
- **Incumbent:** a finalist must beat `architect-scout` on rubric mean by more than noise to justify an A/B.
- Screening is never `Ship`. Finalists go to an n ≥ 4 A/B under `evaluating-local-models`.
