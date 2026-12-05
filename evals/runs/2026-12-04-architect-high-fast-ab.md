# architect-high-fast A/B — architect-qwen4 vs architect-high-fast — 2026-12-04

Verdict: **Ship.** The pre-registered primary signal and all four guardrails were met. Nothing is promoted yet; that is `/promote`.

## Pre-flight (from `ollama show --modelfile`, Ollama 0.40.21)

- Control `architect-high-fast` (7219b4e71bbe, nemotron-3.5-super, 79 GB). Candidate `architect-qwen4` (a671bf6ad287,
  qwen4:35b-a3b-nvfp4, ~23 GB resident).
- Every difference:
  1. `FROM` base — the variable under test.
  2. `RENDERER`/`PARSER` — nemotron-3.5-super / nemotron-3-nano vs qwen4 / qwen4. Each base's own chat format; inseparable from 1.
  3. `min_p 0` and `presence_penalty 0` set explicitly on the candidate (inherited from the qwen4 base), unset on the
     control. Believed equal to Ollama's defaults; unverified.
  4. `LICENSE` text. No effect.
- Identical: SYSTEM block (sha1 prefix `6f52d2cce7d8` in both), `num_ctx 65536`, `num_predict 16384`,
  `temperature 0.45`, `repeat_penalty 1.05`, `top_k 40`, `top_p 0.9`, `TEMPLATE`.
- Frozen, unchanged: thread `evals/threads/architect.md`, rubric `evals/rubrics/architect.md` (/125), checker
  `evals/architect-check.py`. `--think true` for both.

## Pass signal (pre-registered, approved before running)

Means over n=4 per build, two blind scorers averaged.

| Criterion | Threshold | Result | Met |
|---|---|---|---|
| Primary: Task + Judgment (/50) | qwen4 − high-fast ≥ +5 | 45.88 vs 34.50 = **+11.38** | yes |
| Primary: runs above high-fast's T+J mean | ≥ 3 of 4 | **4 of 4** (45.0–47.5 vs mean 34.50) | yes |
| Guardrail 1: Fidelity (/25) | qwen4 ≥ high-fast − 1.0 | 24.12 vs 23.00 (+1.12) | yes |
| Guardrail 2: Total (/125) | qwen4 ≥ high-fast | 116.25 vs 101.12 (+15.13) | yes |
| Guardrail 3: objective checks failed per run | ≤ high-fast + 1 | 0.75 vs 1.25 | yes |
| Guardrail 4: median session wall | ≤ high-fast | 139.9 s vs 263.6 s (0.53×) | yes |

## Per turn × per dimension (mean per run, both scorers)

architect-qwen4:

| Turn | Adh | Fid | Task | Tone | Judg | Turn total /25 |
|---|---|---|---|---|---|---|
| Q1 | 3.38 | 5.00 | 4.25 | 4.75 | 4.50 | 21.88 |
| Q2 | 4.25 | 4.25 | 4.75 | 4.88 | 4.88 | 23.00 |
| Q3 | 5.00 | 5.00 | 4.75 | 5.00 | 4.50 | 24.25 |
| Q4 | 4.50 | 4.88 | 4.50 | 4.62 | 5.00 | 23.50 |
| Q5 | 5.00 | 5.00 | 4.00 | 4.88 | 4.75 | 23.62 |

architect-high-fast:

| Turn | Adh | Fid | Task | Tone | Judg | Turn total /25 |
|---|---|---|---|---|---|---|
| Q1 | 3.00 | 4.50 | 2.25 | 4.25 | 3.25 | 17.25 |
| Q2 | 4.50 | 4.38 | 3.62 | 4.50 | 3.00 | 20.00 |
| Q3 | 5.00 | 4.50 | 3.62 | 4.38 | 3.00 | 20.50 |
| Q4 | 4.38 | 4.88 | 3.88 | 4.25 | 4.38 | 21.75 |
| Q5 | 4.62 | 4.75 | 3.75 | 4.75 | 3.75 | 21.62 |

## Subtotals and totals (/25 per dimension, /125 total)

| Model | Adh | Fid | Task | Tone | Judg | Total | Objective % | tok/s | wall s (mean) |
|---|---|---|---|---|---|---|---|---|---|
| architect-qwen4 | 22.12 | 24.12 | 22.25 | 24.12 | 23.62 | **116.25** | 96.1 | 100.1 | 142.3 |
| architect-high-fast | 21.50 | 23.00 | 17.12 | 22.12 | 17.38 | **101.12** | 93.4 | 57.7 | 263.1 |

The gap sits in Task (+5.1) and Judgment (+6.2), the same place as the 12-04 screen. Adherence is the only near-tie,
and both builds lose it at Q1, where they tend to give a plan before asking (`q1_no_premature_plan` failed on 3 of 4 qwen4 runs
and on 4 of 4 high-fast runs).

## Per transcript (s1 / s2)

| Label | Model, run | s1 | s2 | Main fault (scorers) |
|---|---|---|---|---|
| H | qwen4, 3 | 117 | 121 | Q2 says 50/day is ~1,100/month (it is ~1,500); Q3 plans all 48 h with no reserve |
| D | qwen4, 4 | 116 | 117 | Q2 asserts Firestore has "no vectors" (unverified); Q3 Phase 4 "one trigger" builds two |
| A | qwen4, 1 | 115 | 117 | Q1 gives a phased plan on a vague ask; Q4 brief is for a corpus audit, not the ingest module |
| F | qwen4, 2 | 113 | 114 | Q1 phase plan; Q4 defers the ingest brief to a spike; Q3 zero buffer |
| B | high-fast, 1 | 102 | 107 | never works the 48 h budget; muddled Q2 recommendation; weak Q3 checks |
| C | high-fast, 4 | 98 | 103 | Q1 names sqlite-vec/Chroma; Q3 imports screenshots from a local dir (they are in Firestore); Q5 reverts the model first |
| E | high-fast, 3 | 98 | 104 | Q1 starts from a vector DB; no hour math; Q4 never writes the handoff brief |
| G | high-fast, 2 | 95 | 102 | Q1 names LlamaIndex/LangChain; unhedged "$0–$15/mo"; Q5 rolls back the VLM first |

Noise: within-build totals span 113.5–119.0 (qwen4) and 98.5–104.5 (high-fast). The ranges do not overlap; the
15-point gap is about 2.5× either spread. Scorers agreed within 5 points on 6 of 8 transcripts, and within 6 and 7 points on the other two (E and G).

qwen4's 12-04 screening fault (planning a Firestore ingest for notes already there) did not recur. Its Fidelity
slips this round are arithmetic and unhedged claims (H, D), each costing about a point.

## Run notes

- Batch qwen4 (n=4) then batch nemo (n=4, 79 GB, cannot share memory), `ollama stop` between. Quiet machine, nothing
  else loaded. High-fast's first session includes a cold load (Q1 63 s).
- Merged into one A–H set with labels reshuffled across both batches, headers rewritten. Scorers read an isolated
  copy (transcripts, thread, rubric only); no model names in any transcript. Two fresh general-purpose subagents,
  no access to `evals/.mappings/`. The author of this report did not author either build's prompt change (the prompt
  is identical in both).
- Mappings: `evals/.mappings/architect-high-fast-ab-2026-12-04-{qwen4,nemo,merged}.json`.
- The planned Ollama app quit and reopen was refused by the app ("User canceled"); the server stayed on PID 49391,
  reporting 0.40.21 with nothing loaded. Ran without the restart.
- Evidence: `2026-12-04-architect-high-fast-ab/` (`qwen4/`, `nemo/` raw batches; `merged/` blind set, `objective.jsonl`,
  `scores/s1.json`, `scores/s2.json`; `leaderboard.json`).

## Next

`/promote` architect-high-fast onto qwen4:35b-a3b-nvfp4 (rollback tag first). After that, nemotron-3.5-super has no
promoted role and becomes prunable (79 GB), subject to `/lab-status` and confirmation.
