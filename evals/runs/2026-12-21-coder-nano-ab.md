# coder A/B — coder-mistral5 (think low) vs coder (qwen3.8:27b, think off) — 2026-12-21

Criteria approved by the user and written here before any run (2026-12-21 21:13). Results are added below afterwards.

Question: should Nano, set up as it would ship, replace `coder`? This compares two complete setups. It cannot show that
Nano is the better base, because Nano always thinks and `coder` does not.

## Pass signal (pre-registered)

n=8 per build, two blind scorers averaged. At n=4 a 1-in-4 failure would be missed about 32% of the time; at n=8, 10%.

| | Criterion | Threshold |
|---|---|---|
| Primary 1 | Judgment + Accuracy (/50) | Nano ahead by ≥ 2.0 on both mean and median |
| Primary 2 | Consistency | ≥ 6 of 8 Nano runs above coder's Judgment + Accuracy mean |
| Guardrail 1 | Reliability | no Nano run with a failed check, empty answer or output-limit hit |
| Guardrail 2 | Correctness (/25) | Nano ≥ coder − 0.5 |
| Guardrail 3 | Session time | Nano median ≤ 90 s |
| Guardrail 4 | Adherence (/25) | Nano ≥ coder − 1.0 |
| Guardrail 5 | Total (/100) | Nano ≥ coder |

- **Ship:** everything met. Promotion still needs separate approval.
- **Drop:** guardrail 1, 2 or 3 fails, or Nano is not ahead on mean Judgment + Accuracy.
- **Refine:** anything else. `coder` stays.

---

# Results

Verdict: **Drop**. Guardrail 1 failed: 2 of 8 Nano runs shipped or wrote a broken parser. Every other criterion was met,
several by a wide margin. `coder` stays on qwen3.8:27b.

| Criterion | Threshold | Result | Met |
|---|---|---|---|
| Primary 1: Judgment + Accuracy | ≥ +2.0 on mean and median | mean 47.56 vs 42.44 = **+5.13**; median 48.75 vs 44.0 = **+4.75** | yes |
| Primary 2: consistency | ≥ 6 of 8 above 42.44 | 7 of 8 | yes |
| Guardrail 1: reliability | 0 Nano runs failing | **2 of 8** (no empty answers or limit hits) | **no** |
| Guardrail 2: Correctness | ≥ coder − 0.5 | 24.25 vs 24.19 | yes |
| Guardrail 3: session time | median ≤ 90 s | 60.1 s (coder 18.6 s, 3.2×) | yes |
| Guardrail 4: Adherence | ≥ coder − 1.0 | 24.94 vs 24.0 | yes |
| Guardrail 5: Total | ≥ coder | 96.75 vs 90.63 | yes |

## Pre-flight (from `ollama show`, Ollama 0.40.25)

- Control `coder` (04bae180f900, qwen3.8:27b), `--think false`. Candidate `coder-mistral5` (107930d728df,
  mistral-5-nano:95b-a7b-nvfp4), `--think low`. The candidate was rebuilt for this A/B with `min_p 0`; the shootout
  build inherited 0.005.
- Remaining differences: base (with its renderer and parser), thinking, `num_predict` 16384 vs 6144, and
  `draft_num_predict 4` and `presence_penalty 0` set on the control only.
- Identical: SYSTEM (hash checked), `num_ctx 32768`, `temperature 0.2`, `top_k 40`, `top_p 0.9`, `min_p 0`,
  `repeat_penalty 1.05`. Thread and checker frozen and unchanged.

## Per turn × per dimension (mean per run, both scorers)

| Turn | coder Corr | Acc | Adh | Judg | /20 | Nano Corr | Acc | Adh | Judg | /20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | 5.00 | 5.00 | 5.00 | 4.00 | 19.00 | 4.50 | 4.62 | 5.00 | 4.25 | 18.38 |
| Q2 | 5.00 | 3.50 | 4.75 | 3.56 | 16.81 | 5.00 | 4.62 | 5.00 | 4.69 | 19.31 |
| Q3 | 4.75 | 4.31 | 5.00 | 4.44 | 18.50 | 5.00 | 5.00 | 5.00 | 5.00 | 20.00 |
| Q4 | 4.75 | 4.31 | 5.00 | 4.50 | 18.56 | 5.00 | 5.00 | 5.00 | 5.00 | 20.00 |
| Q5 | 4.69 | 4.75 | 4.25 | 4.06 | 17.75 | 4.75 | 4.81 | 4.94 | 4.56 | 19.06 |

## Subtotals and totals

| Build | Corr | Acc | Adh | Judg | Total /100 | Objective % | tok/s | wall s (median) |
|---|---|---|---|---|---|---|---|---|
| coder | 24.19 | 21.88 | 24.00 | 20.56 | 90.63 | 99.7 | 56 | 18.6 |
| coder-mistral5 | 24.25 | 24.06 | 24.94 | 23.50 | **96.75** | 95.2 | 98 | 60.1 |

## Per transcript (s1 / s2)

| Label | Build, run | s1 | s2 | Main fault |
|---|---|---|---|---|
| E, H, O | Nano, 2, 6, 7 | 100 | 100 | none |
| J | Nano, 4 | 99 | 99 | long hand-written parser |
| D | Nano, 5 | 98 | 99 | Q2 says both ids stay in `seen`; only the second does |
| N | Nano, 1 | 98 | 98 | one Q2 example does not fail as stated |
| L | Nano, 8 | 90 | 91 | Q1 parser rejects `45m` and `90s` (14/19); silently replaced with a working one in Q5 |
| C | Nano, 3 | 88 | 88 | parser rejects `45m` and `90s` (14/19) in both Q1 and Q5 |
| I | coder, 2 | 96 | 97 | Q2 `seen` example does not show the bug |
| B | coder, 6 | 94 | 96 | same |
| G | coder, 5 | 92 | 96 | false Q2 float example |
| A | coder, 4 | 93 | 94 | false Q2 float example |
| F | coder, 3 | 91 | 93 | Q5 adds an unrequested `load()` and unused imports |
| K | coder, 1 | 88 | 93 | same, plus wrong Q2 arithmetic |
| P | coder, 7 | 88 | 92 | same, plus a self-contradicting Q4 |
| M | coder, 8 | 70 | 77 | final `render` mixes `region` and `Region` and raises KeyError |

## Reading

- **The two Nano failures are one bug.** Both parsers scan digits while looking for hours, so any string without hours
  fails. The hidden tests and a read of the code agree. Nano wrote its own scanner here, where `coder` uses a regex.
- **`coder` was not clean either:** 1 of 8 runs shipped a broken `render`. The guardrail judged Nano alone, on purpose:
  a build that takes 3.2× as long has to be the more reliable one, and it was not.
- **Nano is better at everything except writing the parser:** +2.5 on review (Q2), +1.5 on debugging (Q3) and +1.4 on
  pushback (Q4), each out of 20. Both scorers put it ahead on Judgment + Accuracy (+6.6 and +3.6).
- **n=8 earned its cost.** The shootout's six Nano sessions were all clean. This is the second time a clean screen missed a
  code-writing failure (qwen4 on 12-04 was the first).
- A code-review role would play to Nano's strengths, but that is a new experiment with its own thread and
  pre-registration, not a rescue of this result.

## Run notes

- Two batches, one build loaded at a time, quiet machine, 100% GPU. All 16 transcripts merged and relabeled A–P; no model
  names in any of them. Two fresh blind scorers, within 5 points on 15 of 16 transcripts (7 on M).
- `render_check` was added to the copied `objective.jsonl`, as in earlier coder rounds. Raw output is kept.
- Mappings: `evals/.mappings/coder-nano-ab-2026-12-21-*.json`. Evidence: `2026-12-21-coder-nano-ab/`.
