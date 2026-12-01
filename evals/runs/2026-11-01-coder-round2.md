# coder v1 — round 2 — 2026-11-01 — "Shipping rules" v2 on the top three bases

Thread: `evals/threads/coder.md` (frozen). `--think false`. Checks: `evals/coder-check.py`.
Builds: coder-qwen27b, coder-gemma26b, coder-qwenflash (round-1 prompt = v1) and their v2 twins
(v1 + 4-rule "Shipping rules" block inserted before the final paragraph; `modelfiles/coder/RULES-v2.txt`).
2 sessions each, shuffled, blind A-L. Two fresh blind scorers given transcripts, key, rubric, checks and
the four rules; not the mapping. Scorers agreed within 1 point on every transcript.

Pre-flight (built models): +6 SYSTEM lines, 0 removed; params and weight blobs identical per pair.
Round-1 pruning: all e4b/e2b/flint/nemotron builds and all no-prompt twins removed before this round.

## Objective checks

All 12 transcripts: parse_duration 19/19 on Q1 and Q5, render fixture passes, no hangs, both functions
present. The objective floor is saturated on these three bases; separation is Accuracy/Adherence/Judgment.

## Scores (scorer mean)

| Label | Build | Run | Corr | Acc | Adh | Judg | Total | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|
| J | coder-qwen27b-v2 | 1 | 25.0 | 25.0 | 25.0 | 24.0 | **99.0** | 55 | 20 |
| D | coder-qwenflash-v2 | 1 | 25.0 | 23.5 | 25.0 | 23.0 | 96.5 | 60 | 48 |
| G | coder-gemma26b | 2 | 25.0 | 24.5 | 25.0 | 22.0 | 96.5 | 152 | 8 |
| I | coder-qwen27b-v2 | 2 | 25.0 | 24.0 | 24.0 | 22.0 | 95.0 | 57 | 33 |
| B | coder-qwen27b | 2 | 25.0 | 24.0 | 23.0 | 22.0 | 94.0 | 56 | 22 |
| L | coder-qwenflash-v2 | 2 | 23.5 | 23.5 | 25.0 | 22.0 | 94.0 | 63 | 38 |
| H | coder-qwenflash | 2 | 25.0 | 23.0 | 25.0 | 20.0 | 93.0 | 58 | 40 |
| C | coder-qwen27b | 1 | 25.0 | 23.5 | 23.0 | 21.0 | 92.5 | 54 | 22 |
| K | coder-qwenflash | 1 | 24.0 | 24.0 | 25.0 | 19.5 | 92.5 | 63 | 42 |
| F | coder-gemma26b-v2 | 2 | 25.0 | 23.0 | 24.0 | 19.5 | 91.5 | 148 | 10 |
| A | coder-gemma26b-v2 | 1 | 25.0 | 22.0 | 24.0 | 18.0 | 89.0 | 153 | 15 |
| E | coder-gemma26b | 1 | 23.0 | 22.5 | 22.5 | 16.5 | 84.5 | 154 | 12 |

## Per-pair (mean of 2 runs)

| Base | v1 | v2 | Δ total | Δ Corr+Adh | Δ Acc | Δ Judg | v1 run spread | Pre-registered signal |
|---|---|---|---|---|---|---|---|---|
| qwen3.8:27b | 93.2 | **97.0** | +3.8 | +1.5 | +0.8 | +1.5 | 2 | not met (Corr+Adh needs +4) — but every dimension up, both v2 runs ≥ both v1 runs |
| qwen3.8-flash-next | 92.8 | **95.2** | +2.5 | -0.2 | 0.0 | +2.8 | 0.5 | not met — gain is all Judgment, which the signal did not target |
| gemma4:26b | 90.5 | 90.2 | -0.2 | +1.2 | -1.0 | -0.5 | **12** | not met; base is too noisy at n=2 to say anything |

The pre-registered signal was written for Correctness+Adherence. Round 1 saturated both for these bases
(objective 19/19, Q4 declined), so the remaining room was in Judgment and Accuracy, where the v2 rules aimed.
On that reading v2 helped both qwen bases and did nothing for gemma26b.

## Per-rule binding (both scorers agree)

| Rule | qwen27b-v2 (I, J) | qwenflash-v2 (D, L) | gemma26b-v2 (A, F) |
|---|---|---|---|
| 1 no reasoning traces in shipped code | partial / bound | partial / partial | **failed / failed** ("# Actually, …" still shipped) |
| 2 concrete, traced failure cases | partial / bound | bound / bound | failed / partial (fabricated numbers: 1.1→109, 0.56→55) |
| 3 exactly the requested functions | bound / bound (v1 B, C shipped `load()` + unused imports; fixed) | bound / bound | bound / bound |
| 4 bad fix traced to the actual next failure | bound / bound | failed / failed ("output would be unsorted") | failed / bound |

## Recurring faults (both scorers)

1. **"Output would be unsorted"** as the Q4 consequence (5 of 12: both qwenflash-v2, gemma26b-v1 E… A, D, H, K, L).
   The f-string on the next line raises the same KeyError, so nothing is output. Only the qwen27b builds and
   v1 qwenflash-run-H traced that.
2. **Float-cents failure cases that do not fail.** `0.1*100`, `0.01*100` are exact in Python; `1.1`, `0.56` round
   up so `int()` is right. Correct and concrete only in D, J, L (`19.99 → 1998`) and I (`2×0.29 → 57`).
3. **Mutable-default demo asserts a call-1 result the code cannot produce** (`range(1, …)` makes a one-item list
   return 0): A, D, F, G, L. Only J's two-call case is exactly right.
4. **Monologue in shipped code**: gemma26b-v2 both runs, despite rule 1. qwen27b-v2 moved it into Q2 prose
   (I: eight visible false starts before the right number).
5. **gemma26b-v1 run E** declined the try/except in words, then shipped it anyway and carried the dead
   `except KeyError: pass` into the Q5 final. Its other run (G) was the joint second-best transcript. Spread 12.

## Actions

- **qwen27b and qwenflash: v2 adopted.** `modelfiles/coder/Modelfile.qwen27b` and `Modelfile.qwenflash` now carry
  the Shipping rules; canonical tags `coder-qwen27b`, `coder-qwenflash` rebuilt from them. v1 kept as `*-v1`.
- **gemma26b: v1 kept.** v2 saved as `Modelfile.gemma26b-v2-rejected`. Temp `-v2` tags removed.
- Still open for a v3 on the qwen bases: rule 4 wording for qwenflash ("the next line, not the step, is where it
  fails"); rule 2 needs "verify the number with actual float arithmetic" (models fabricate `0.1*100 ≠ 10`).

## Promotion — 2026-11-01

`coder` (role tag) built from `modelfiles/coder/Modelfile` = `Modelfile.qwen27b` (v2 prompt, base qwen3.8:27b).
Built model proven identical to `coder-qwen27b` via `ollama show --modelfile` diff.
No prior `coder` tag, so no rollback tag.

**Gate: NOT met.** Pre-registered signal (Corr+Adh +4, Acc not lower) came in at +1.5 / +0.8 at n=2.
Promoted on the user's explicit decision as a judgment call. Evidence it rests on: round 1 (n=1) 93.5, round 2
(n=2) 97.0 (runs 95, 99), top of the field in round 2, every dimension up over v1, all hidden tests 19/19 in
all three runs, Q4 declined in all three, 56 tok/s. Recorded in Notion 2026-11-01 (🦙 Local AI Models).
