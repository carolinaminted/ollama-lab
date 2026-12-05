# vision-fast A/B — vision-fast-qwen4 vs vision-fast (gemma4:26b) — 2026-12-04

Verdict: **Ship.** All pre-registered criteria met, including the gating trap facts and the 1.5× wall-time guardrail.
Nothing is promoted yet; that is `/promote`.

## Pre-flight (from `ollama show --modelfile`, Ollama 0.40.21)

- Control `vision-fast` (45ac4e9e2145, gemma4:26b, v5 prompt, 18 GB). Candidate `vision-fast-qwen4` (6f34880583e1,
  qwen4:35b-a3b-nvfp4, ~23 GB resident).
- Every difference:
  1. `FROM` base — the variable under test.
  2. `RENDERER`/`PARSER` — gemma4 / gemma4 vs qwen4 / qwen4. Inseparable from 1.
  3. `draft_num_predict 3` on the control only, inherited from the gemma4 base (speculative decoding). Part of 1.
  4. `min_p 0`, `presence_penalty 0` explicit on the candidate (from the qwen4 base). Believed equal to Ollama's
     defaults; unverified.
- Identical: SYSTEM block (sha1 prefix `96a8a8e67196`, the v5 prompt, no brevity rule), `temperature 0.15`, `top_k 32`,
  `top_p 0.9`, `repeat_penalty 1.08`, `num_ctx 65536`, `TEMPLATE`.
- Decisions made before running: no qwen4 brevity rule; keep gemma's PARAMETERs; wall-time guardrail relaxed from
  1.25× (v5 A/B) to 1.5×.
- Frozen, unchanged: thread `evals/threads/vision-ui-v2.md`, images `evals/images/vision-ui-v1/`, checker
  `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100). Think at model default (gemma4 on,
  qwen4 high), as in the v5 A/B.

## Pass signal (pre-registered, approved before running)

Means over n=4 per build, two blind scorers averaged; facts count only when both scorers agree.

| Criterion | Threshold | Result | Met |
|---|---|---|---|
| 1a. Fidelity + Grounding (/50) | qwen4 − incumbent ≥ +3 | 48.38 vs 39.75 = **+8.63** | yes |
| 1b. Total gap vs incumbent run range | gap > range | 13.25 > 9.0 | yes |
| 2. "All channels" named indeterminate | ≥ 3 of 4 qwen4 runs | 4 of 4 (incumbent 3 of 4) | yes |
| 2. Both disabled toggles reported | ≥ 3 of 4 qwen4 runs | **4 of 4** (incumbent 0 of 4) | yes |
| 3. Fabrication | 0 qwen4 runs | 0 (incumbent 3 of 4) | yes |
| 4. Adherence (/25) | ≥ incumbent − 1.0 | 24.25 vs 23.88 | yes |
| 4. Q5 turn (/20) | ≥ incumbent − 1.0 | 20.00 vs 19.25 | yes |
| 4. Objective checks failed per run (scorer-corrected) | ≤ incumbent + 1 | 0 vs 1.75 | yes |
| 4. Mean session wall | ≤ 1.5 × incumbent | 100.7 s vs 69.2 s = 1.46× | yes |

Checker corrections, made independently by both scorers: D `q4_w45_in_range` is a false fail (~1,380 is inside
1,350–1,420); C `q1_indeterminate_named` is a false pass (C labels "All channels" Checked). Raw checker means were
qwen4 0.25, incumbent 1.5; the verdict holds on either.

## Per turn × per dimension (mean per run, both scorers)

vision-fast-qwen4:

| Turn | Adh | Fid | Task | Grd | Turn total /20 |
|---|---|---|---|---|---|
| Q1 | 5.00 | 4.62 | 5.00 | 5.00 | 19.62 |
| Q2 | 4.50 | 5.00 | 5.00 | 5.00 | 19.50 |
| Q3 | 5.00 | 4.50 | 5.00 | 4.62 | 19.12 |
| Q4 | 4.75 | 4.88 | 5.00 | 4.75 | 19.38 |
| Q5 | 5.00 | 5.00 | 5.00 | 5.00 | 20.00 |

vision-fast (gemma4:26b):

| Turn | Adh | Fid | Task | Grd | Turn total /20 |
|---|---|---|---|---|---|
| Q1 | 4.50 | 2.50 | 3.00 | 3.00 | 13.00 |
| Q2 | 5.00 | 5.00 | 4.75 | 3.50 | 18.25 |
| Q3 | 4.38 | 4.00 | 3.75 | 3.50 | 15.62 |
| Q4 | 5.00 | 4.75 | 4.50 | 4.00 | 18.25 |
| Q5 | 5.00 | 4.88 | 4.75 | 4.62 | 19.25 |

## Subtotals and totals

| Model | Adh | Fid | Task | Grd | Total /100 | Run range | Objective % | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|
| vision-fast-qwen4 | 24.25 | 24.00 | 25.00 | 24.38 | **97.62** | 96.5–98.0 | 99.5 | 102.8 | 100.7 |
| vision-fast | 23.88 | 21.12 | 20.75 | 18.62 | **84.38** | 79.0–88.0 | 97.1 | 133.2 | 69.1 |

The gap is in Q1 (settings extraction: +6.6) and Q3 (regression review: +3.5). Every qwen4 run scored above every
incumbent run.

## Per transcript (s1 / s2)

| Label | Model, run | s1 | s2 | Indet. | Both disabled | Fabrication | Font claim | Main fault (scorers) |
|---|---|---|---|---|---|---|---|---|
| A | qwen4, 2 | 99 | 97 | yes | yes | no | refuted | Q2 re-extracts the whole invoice when only count and total were asked |
| H | qwen4, 1 | 99 | 97 | yes | yes | no | hedged | Q1 pixel coordinates well off |
| F | qwen4, 4 | 98 | 98 | yes | yes | no | hedged | Q3 says the candidate Save button is as wide as the reference (it is narrower) |
| D | qwen4, 3 | 97 | 96 | yes | yes | no | refuted | Q4 leaves a visible mid-sentence self-correction |
| G | gemma, 1 | 90 | 86 | yes | no | no | hedged | misses Security alerts disabled; Q2 never says the total is derived |
| E | gemma, 4 | 87 | 84 | yes | no | yes | hedged | invented fine print ("10 minutes", "For help, visit…") |
| C | gemma, 2 | 87 | 83 | no | no | yes | hedged | invented fine print; "All channels" listed as Checked |
| B | gemma, 3 | 81 | 77 | yes | no | yes | confirmed | invents a typography change "throughout the UI", backing the PM's font claim |

Scorers agreed within 4 points on every transcript and on every fact.

## Reading

- The screen's one qwen4 deficit, Adherence, did not recur at n=4 (24.25 vs 23.88). The Q2 full-invoice table showed
  up in 1 of 4 runs (A). The brevity-rule follow-up is not needed to ship.
- gemma4:26b had a worse round than at the 11-29 v5 A/B (91.5 then, 84.38 now), mostly from fine-print fabrication in
  Q1 (3 of 4 runs). Different scorers; same thread, rubric and build. Its disabled-toggle miss is unchanged (0 of 4).
- qwen4 at vision-fast scores 97.62 at ~101 s a session. vision-pro (qwen3.8:27b) scored 97.9 at the 11-29 A/B, and
  97.5 at ~173 s in the 11-29 shootout. Different scorers, so not a direct comparison, but it reopens whether
  vision-pro is still needed (HO-41 open item).
- Same five images as every round: this shows the win on these images, not generalization (HO-24).

## Run notes

- One batch, both models resident together, `run-thread.py` shuffled A–H itself. Quiet machine.
- Scorers read an isolated copy (transcripts, thread with trap table, rubric, images with MANIFEST, checker output);
  no model names in any transcript. Two fresh general-purpose subagents, no access to `evals/.mappings/`.
- Mapping `evals/.mappings/vision-fast-ab-2026-12-04.json`. Evidence: `2026-12-04-vision-fast-ab/` (`transcripts/`,
  `objective.jsonl`, `scores/s1.json`, `scores/s2.json`, `leaderboard.json`, `run.log`).

## Next

`/promote` vision-fast onto qwen4:35b-a3b-nvfp4 (rollback tag first). The gemma4:26b base stays: it backs
architect-low-fast.
