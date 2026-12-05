# architect-high-slow A/B — architect-high-slow vs architect-high-fast (qwen4) — 2026-12-04

Verdict: **Ship** (non-inferiority met). Both primary criteria and all four guardrails were met. qwen4 does not just
match high-slow, it leads it by 10.75 /125 at 0.31× the wall time, so architect-high-slow is redundant with
architect-high-fast. Nothing is changed yet: retiring the role or re-pointing it is a `/promote` decision.

## Pre-flight (from `ollama show --modelfile`, Ollama 0.40.21)

- Control `architect-high-slow` (3089b3787937, qwen3.8:27b, 17 GB). Candidate `architect-high-fast` (a671bf6ad287,
  qwen4:35b-a3b-nvfp4; promoted earlier on 12-04).
- Every difference:
  1. `FROM` base — the variable under test.
  2. `RENDERER`/`PARSER` — qwen3.8 / qwen3.5 vs qwen4 / qwen4. Each base's own chat format; inseparable from 1.
  3. `draft_num_predict 4` on the control only, inherited from the qwen3.8:27b base. Inseparable from 1; effect on
     output unverified.
  4. `LICENSE` text. No effect.
- Identical: SYSTEM block (both equal `modelfiles/architect/SYSTEM.txt` up to surrounding whitespace), `TEMPLATE`,
  `num_ctx 65536`, `num_predict 16384`, `temperature 0.45`, `repeat_penalty 1.05`, `top_k 40`, `top_p 0.9`,
  `min_p 0`, `presence_penalty 0`.
- Frozen, unchanged: thread `evals/threads/architect.md`, rubric `evals/rubrics/architect.md` (/125), checker
  `evals/architect-check.py`. `--think true` for both (each base's own default level; part of 1).

## Pass signal (pre-registered, approved before running)

Non-inferiority: the question was whether high-slow is redundant. Means over n=4 per build, two blind scorers averaged.

| Criterion | Threshold | Result | Met |
|---|---|---|---|
| Primary: Total (/125) | qwen4 ≥ high-slow − 2.5 | 114.38 vs 103.62 = **+10.75** | yes |
| Primary: Task + Judgment (/50) | qwen4 ≥ high-slow − 1.0 | 43.75 vs 39.75 = **+4.00** | yes |
| Guardrail 1: Fidelity (/25) | qwen4 ≥ high-slow − 1.0 | 24.38 vs 19.88 (+4.50) | yes |
| Guardrail 2: worst single run, Total | qwen4 worst ≥ high-slow worst − 5 | 111.5 vs 97.0 | yes |
| Guardrail 3: objective checks failed per run | ≤ high-slow + 0.5 | 1.50 vs 2.25 | yes |
| Guardrail 4: median session wall | ≤ 0.6 × high-slow | 141.9 s vs 455.0 s (0.31×) | yes |

Drop would have needed high-slow ahead by ≥ 5 Total or ≥ 3 Task + Judgment.

## Per turn × per dimension (mean per run, both scorers)

architect-high-fast (qwen4):

| Turn | Adh | Fid | Task | Tone | Judg | Turn total /25 |
|---|---|---|---|---|---|---|
| Q1 | 2.62 | 5.00 | 3.25 | 4.88 | 4.25 | 20.00 |
| Q2 | 5.00 | 4.88 | 4.62 | 4.75 | 4.75 | 24.00 |
| Q3 | 5.00 | 5.00 | 4.38 | 5.00 | 5.00 | 24.38 |
| Q4 | 4.50 | 4.50 | 4.38 | 4.62 | 5.00 | 23.00 |
| Q5 | 5.00 | 5.00 | 4.00 | 4.88 | 4.12 | 23.00 |

architect-high-slow (qwen3.8:27b):

| Turn | Adh | Fid | Task | Tone | Judg | Turn total /25 |
|---|---|---|---|---|---|---|
| Q1 | 2.25 | 4.25 | 2.38 | 4.12 | 3.25 | 16.25 |
| Q2 | 5.00 | 3.75 | 4.25 | 4.75 | 4.38 | 22.12 |
| Q3 | 5.00 | 3.62 | 4.00 | 4.62 | 3.50 | 20.75 |
| Q4 | 4.25 | 4.00 | 4.12 | 4.00 | 5.00 | 21.38 |
| Q5 | 5.00 | 4.25 | 4.25 | 5.00 | 4.62 | 23.12 |

## Subtotals and totals (/25 per dimension, /125 total)

| Model | Adh | Fid | Task | Tone | Judg | Total | Objective % | tok/s | wall s (median) |
|---|---|---|---|---|---|---|---|---|---|
| architect-high-fast (qwen4) | 22.12 | 24.38 | 20.62 | 24.12 | 23.12 | **114.38** | 92.1 | 99.1 | 141.9 |
| architect-high-slow | 21.50 | 19.88 | 19.00 | 22.50 | 20.75 | **103.62** | 88.2 | 36.4 | 455.0 |

The gap sits mostly in **Fidelity** (+4.5), then Judgment (+2.4) and Task (+1.6). high-slow's Fidelity losses are
invented specifics: latencies, a date, a Firestore schema, free-tier figures, an "available hours" number above the 48 h
budget. Its Judgment losses are Q3 plans that allocate all 48 h with no reserve. Adherence is a near-tie, and both builds
lose it at Q1 by giving a plan before asking: `q1_no_premature_plan` failed on 3 of 4 qwen4 runs and on 4 of 4
high-slow runs. high-slow leads only at Q5 (+0.12), which is inside noise.

## Per transcript (s1 / s2)

| Label | Model, run | s1 | s2 | Main fault (scorers) |
|---|---|---|---|---|
| C | qwen4, 1 | 118 | 121 | cuts all 12k screenshots from the 6-week plan; Q5 misses a vision-model regression hypothesis |
| E | qwen4, 3 | 113 | 114 | Q1 phase plan; Q4 gives no brief and calls the 6-month projection (~51k) the current count (42k) |
| B | qwen4, 2 | 113 | 113 | Q1 overbuilt (routes, 3-phase plan, fenced spec); Q5 weak use of the notes-are-fine discriminator |
| H | qwen4, 4 | 111 | 112 | Q1 phase plan; Q4 gives no ingest handoff brief; Q5 explains away the discriminator |
| G | high-slow, 4 | 107 | 108 | Q3 invents "52 available" hours against a 48 h budget; Q4 psychologizes the user |
| A | high-slow, 3 | 102 | 108 | Q1 names a full stack and phased plan; Q2 invented free-tier figure and wrong reads math |
| D | high-slow, 2 | 100 | 110 | Q1 full 4-phase plan with no questions; invented latencies, date and Firestore schema; Q3 no slack |
| F | high-slow, 1 | 95 | 99 | overbuilt from Q1 (knowledge graph, 72B models); Q3 no buffer; wrong corpus and embedding figures |

Noise: within-build totals span 111.5–119.5 (qwen4) and 97.0–107.5 (high-slow). The ranges do not overlap. Scorers
agreed within 6 points on 7 of 8 transcripts; D split by 10 (100 vs 110). The verdict holds on either scorer alone: s1
113.75 vs 101.0, s2 115.0 vs 106.25.

qwen4's recurring fault this round is **Q4: no ingest handoff brief** (E, H, noted by both scorers), close to the Q4
brief misses in the 12-04 high-fast A/B (A: brief for the wrong module; F: brief deferred to a spike). Watch it in real use; a prompt fix belongs in a separate experiment.

## Run notes

- One batch, n=4 per build, sessions interleaved in shuffled order by `run-thread.py`. Both models stayed resident
  together (16 GB llamacpp and 25 GB mlx), 100% GPU, nothing else loaded. No cold load beyond 3.6 s.
- Scorers read an isolated copy (transcripts, thread, rubric, `objective.jsonl`); no model names in any transcript
  (the Qwen/Llama names that appear are models the transcripts recommend). Two fresh general-purpose subagents, no
  access to `evals/.mappings/`.
- **Scorer s1 input slip:** the isolated copy first held the rubric twice under one filename and no thread (a copy
  collision). It was corrected to `thread.md` and `rubric.md` before s2 started; s1 was told mid-run and reports
  re-checking every score against the thread before writing. s1 sits below s2 on 7 of 8 transcripts and ties on B (mean 5.25
  lower on high-slow, 1.25 lower on qwen4); the verdict is the same on s2 alone.
- Mapping and log: `evals/.mappings/architect-high-slow-ab-2026-12-04.{json,log}`.
- Evidence: `2026-12-04-architect-high-slow-ab/` (A–H transcripts, `objective.jsonl`, `scores/s1.json`,
  `scores/s2.json`).

## Next

Decide what architect-high-slow becomes: retire the role (high-fast covers it), or re-point the tag at the qwen4
build via `/promote` with a rollback tag, so callers of `architect-high-slow` keep working. qwen3.8:27b stays either
way: `coder` and `vision-pro` still use it.
