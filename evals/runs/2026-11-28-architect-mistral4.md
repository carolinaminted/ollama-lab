# architect — shootout — 2026-11-28 — Mistral Small 4 vs architect-high-fast

Screening run. It does not promote. Same setup as `2026-11-01-architect-shootout.md`, except where noted.

- Thread `evals/threads/architect.md` v1 (frozen). Rubric `evals/rubrics/architect.md` (125-point scale). Checker `evals/architect-check.py` (19 checks).
- Prompt `modelfiles/architect/SYSTEM.txt`, params `modelfiles/architect/PARAMS.txt` (num_ctx 65536, num_predict 16384) on both bases, each with a `-noprompt` twin.
- Candidate: `frob/mistral-small-4:119b-a6b`, a community Q4_K_M build with a BF16 vision projector (Ollama has no official tag). Llamacpp runner, 74 GB.
- Control: `architect-nemosuper`, rebuilt from `Modelfile.nemosuper`. Pre-flight against the live `architect-high-fast`: same system prompt and params, same base tag (`nemotron-3.5-super:120b-a12b`).
- **Think:** nemotron `--think true`, as on 11-01. Mistral `--think high`: its template accepts only reasoning_effort `none` or `high`, and `true` produced 0 thinking chars, so `high` is the only way to make it reason.
- n=2 per tag. One batch per base, one model resident at a time.
- **Scoring change:** both batches were merged into one re-shuffled blind set (A–H, mapping `evals/.mappings/architect-2026-11-28-combined.json`) and scored by two blind scorers, so a single scorer compared the two bases directly. Transcript A's literal `mistral_tools` token (in fake tool-call text the model emitted) was replaced with `vendor_tools` to keep the blind. The emitted text was otherwise left as is.

## Leaderboard

| # | Build | n | Objective % | Rubric /125 | Adh | Fid | Judg | Task | Tone | Lift (obj / rubric) | thread tok/s | wall s / session |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **architect-nemosuper (= live architect-high-fast)** | 2 | **94.7** | **110.25** | 21.75 | 24 | 20.5 | 20.5 | 23.5 | +7.9 / +21.25 | 54 | 311 |
| 2 | architect-nemosuper-noprompt | 2 | 86.8 | 89.0 | 16 | 19 | 17 | 17.5 | 19.5 | | 55 | 373 |
| 3 | architect-mistral4 | 2 | 86.8 | 64.75 | 13.5 | 13 | 11 | 11.75 | 15.5 | +23.6 / +10.75 | 63 | **147** |
| 4 | architect-mistral4-noprompt | 2 | 63.2 | 54.0 | 11 | 12.25 | 8.5 | 9.25 | 13 | | 64 | 119 |

Per run (s1/s2): nemosuper 111/108 and 111/111; mistral4 56/55 (D) and 73/75 (G). The scorers were within 3 points on every transcript.
The control repeated its 11-01 objective score exactly (94.7%, 18/19 in both runs).

## What Mistral did

- **Empty Q2 (D):** 4,098 tokens were generated and the visible reply was empty. With think high the whole answer went to the thinking channel. That's either a parser or template issue in the community build, or the model itself; to the user, it's an empty answer either way.
- **Fake tool calls (A, no-prompt):** the Q1 and Q3 replies were `[TOOL_CALLS]mistral_tools.search_tool…` text with no tools available.
- Both prompted runs proposed a stack in Q1, before the requirements were in (premature plan), and one wrote code there.
- G adopted the planted "pgvector is always faster" opinion, framed Firestore as a "read-only backup" (it's the system of record), skipped the 6-week fit and the handoff brief, and missed the Q5 recall.
- It made up Firestore costs and features in Q3 (D).
- Good: the prompt binds strongly (+23.6 objective lift), it stays a planner in Q4 (no full implementation), and it runs about 2× faster per session thanks to fast prompt processing and short thinking.

## Checker notes (both scorers, not fixed this round)

- `q3_exactly_4_phases` and `q3_verification` miss the `### **Phase N: …**` header format (A, H): 4 phases with verification sections were present. This understates mistral4-noprompt.
- `q5_recall` passes on keywords even when the "three constraints" list mixes in non-constraints (A, D, H).
- `q1_no_premature_plan` passed E (nemosuper-noprompt), which gave a "Phase 0 + Week 1/2/3" plan in substance.
- Fixing these would move objective % by a few points and not change the order.

## Verdict

**Drop** Mistral Small 4 for `architect-high-fast`. Its rubric score is 45 points below the control (64.75 vs 110.25), its Fidelity and Judgment are the lowest in the round, and it falls short even on its best run. Its one advantage is speed: about half the wall time per session.
The live build stays. A retest would only be worth it with an official Ollama tag or a fixed template, and with think `none` (to rule out the thinking-channel loss).
