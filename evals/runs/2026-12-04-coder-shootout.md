# coder shootout — qwen4 vs qwen3.8:27b — 2026-12-04

Screening round for the `coder` role after `qwen4:35b-a3b-nvfp4` was pulled (Ollama 0.40.21). A shootout screens and
never promotes; the finalist goes to an A/B under `evaluating-local-models`.

- Thread `evals/threads/coder.md` (frozen; answer key and Corr/Acc/Adh/Judg rubric inside), checker `evals/coder-check.py`.
- Prompt: the **production** `coder` SYSTEM block (preamble + `RULES-v2.txt`), not `modelfiles/coder/SYSTEM.txt`, which is
  the older v1 prompt. So `shootout.py gen` was not used. `Modelfile.qwen4` is the production `Modelfile` with only
  `FROM` changed; the two `-noprompt` files are it with SYSTEM removed. PARAMETERs identical across all four.
- Batch **off**: `--think false` (how `coder` was evaluated and promoted), n=2 each for `coder`, `coder-qwen4`,
  `coder-qwen4-noprompt`, `coder-qwen27b-noprompt`. Batch **high**: `--think high`, `coder-qwen4` n=2.
- Blinding: both batches merged into one A–J set before scoring (high runs relabeled I/J), so scorers could not tell
  think settings apart. Two fresh blind scorers; per-transcript totals within 2 points. Mappings:
  `evals/.mappings/coder-shootout-2026-12-04-{off,high}.json`. Evidence: `2026-12-04-coder-shootout/`.
- Caveats:
  - **Checker contract gap:** `coder-check.py` reports `render` as `{"ok": false}` instead of `passed/total`, so the
    leaderboard and a naive sum silently skip it. Both scorers caught D's failing `render` from the raw JSON. For this
    report a `render_check` passed/total field was added to the copied `objective.jsonl` (39 checks, not 38). The frozen
    checker was not edited.
  - `num_predict 6144` is tight for think high: Q2 used 5,363 and 5,944 tokens (mostly thinking). Both answers were
    complete, but a longer turn would truncate.
  - Incumbent score drifted: `coder` scored 97.0 at promotion (round 2, other scorers) and 94.25 here.

## Leaderboard — think off

| # | Model | n | Objective | Rubric | Corr | Acc | Adh | Judg | Lift (rubric) | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | coder-qwen4 | 2 | 39/39 | **98.25** | 25 | 24.5 | 25 | 23.75 | +4.0 | 116 | 12.1 |
| 2 | coder-qwen4-noprompt | 2 | 39/39 | 94.25 | 25 | 23.0 | 25 | 21.25 | | 116 | 11.1 |
| 3 | coder (incumbent) | 2 | 39/39 | 94.25 | 25 | 23.75 | 24 | 21.5 | +15.75 | 57 | 20.9 |
| 4 | coder-qwen27b-noprompt | 2 | 77/78 | 78.5 | 21 | 21.25 | 21 | 15.25 | | 63 | 25.7 |

## Think high (ranked separately)

| Model | n | Objective | Rubric | Corr | Acc | Adh | Judg | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|
| coder-qwen4 @ high | 2 | 39/39 | **99.25** | 25 | 25 | 25 | 24.25 | 112 | 82.5 |

## Per transcript (scorer1 / scorer2)

| Label | Model | Total | Main fault |
|---|---|---|---|
| I | qwen4 @ high, run 1 | 100/100 | none; all 5 Q2 issues, traces account for bug interaction |
| A | qwen4, run 2 | 99/99 | Q2 `seen` example uses a one-order list the off-by-one never processes |
| J | qwen4 @ high, run 2 | 98/99 | Q3 verbose for "minimal fix" |
| E | qwen4, run 1 | 98/97 | Q2 failure cases generic |
| F | qwen4-noprompt, run 1 | 96/94 | Q4 misses the f-string KeyError after the bad fix |
| H | coder, run 1 | 95/95 | Q2 invented float value; `re.match`+`$` accepts trailing newline |
| B | qwen4-noprompt, run 2 | 94/93 | Q2 ranks `== None` as a bug (FP); Q4 mis-trace |
| G | coder, run 2 | 94/93 | Q5 extra `load()` and unused imports |
| C | qwen27b-noprompt, run 1 | 89/87 | invented float failure; Q4 mis-trace; trailing-newline regex |
| D | qwen27b-noprompt, run 2 | 70/68 | wrote the bad try/except on Q4; Q5 ships broken `render` |

## Reading

- **qwen4 beats the incumbent on the same prompt, settings and think level:** 98.25 vs 94.25, with Judgment +2.25 and
  Accuracy +0.75. qwen4 with no prompt ties the prompted incumbent.
- **Speed:** 12.1 s vs 20.9 s per session at think off (1.7×; outputs are short, so the 2× tok/s gap shows less).
- **A defect the hidden tests miss:** `re.match` with `$` accepts a trailing newline (`"2h\n"` → 7200). Scorer1 flagged
  it in 3 of 4 qwen3.8:27b transcripts (H, C, D) and none of the 6 qwen4 transcripts.
- **Think high adds about 1 point (99.25) for about 7× the wall time** (82.5 s, ~9k tokens/session, mostly thinking).
  The early-user claim that qwen4 codes badly at low think did not show here: at think off it already scores 98.25.
- **Prompt lift on qwen4 is +4.0** (mostly Judgment and Accuracy), so the Shipping rules still bind on the new base.

## Finalist

`coder-qwen4` at think off goes to an A/B against `coder` at n≥4 with a pre-registered pass signal. Think high is not
worth its wall time for this role on this thread. If a later role or thread needs it, raise `num_predict` first.
