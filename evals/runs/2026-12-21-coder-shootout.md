# coder shootout — Mistral 5 Nano vs qwen3.8:27b — 2026-12-21

Screening round for the `coder` role after `mistral-5-nano:95b-a7b-nvfp4` was pulled (Ollama 0.40.25, preview weights
released 2026-12-17). A shootout screens and never promotes; the finalist goes to an A/B.

**Result: Nano is a finalist.** It scored 98.75 vs 83.5 /100 for the live `coder`, and all six Nano sessions passed
every hidden check. The size of the gap is not trustworthy: one of the two live runs shipped a broken parser. Nano also
takes about 3× as long per session.

- Thread `evals/threads/coder.md` (rubric and answer key inside, /100), checker `evals/coder-check.py`. Frozen, unchanged.
- Prompt: the production `coder` SYSTEM block. `shootout.py gen` was not used, because `modelfiles/coder/SYSTEM.txt` is
  the older v1 prompt.
- n=2 per row, four batches, one build loaded at a time. Quiet machine, 100% GPU.
- **Not like-for-like, by necessity:**
  - Thinking: Nano cannot turn it off (levels are low, high, max; `think: false` still thinks). Nano ran at low and at
    high. `coder` ran at its production setting, off.
  - `num_predict`: 16,384 on the Nano builds, 6,144 on `coder`, so that thinking could not truncate an answer. No turn
    exceeded 5,322 tokens, so the higher cap was never needed.
  - Nano also inherits `min_p 0.005` from its base.
- Blinding: all four batches merged into one shuffled A–H set and scored by two fresh blind scorers. Totals within 2
  points on every transcript. No model names in any transcript.
- `render_check` was added to the copied `objective.jsonl` (39 checks), as on 12-04, because the frozen checker reports
  `render` in a shape the leaderboard skips. The raw output is kept as `objective.raw.jsonl`.
- `coder-qwen4` was left out: it was dropped in the 12-04 A/B.
- Evidence: `2026-12-21-coder-shootout/`. Mappings: `evals/.mappings/coder-shootout-2026-12-21-*.json`.

## Leaderboard (/100)

| # | Model | Think | n | Objective % | Rubric | Corr | Acc | Adh | Judg | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | coder-mistral5 | low | 2 | 100 | **98.75** | 25.0 | 24.75 | 25.0 | 24.0 | 90 | 84 |
| 2 | coder-mistral5 | high | 2 | 100 | 98.5 | 25.0 | 25.0 | 25.0 | 23.5 | 92 | 110 |
| 3 | coder-mistral5-noprompt | low | 2 | 100 | 95.25 | 24.5 | 24.0 | 24.75 | 22.0 | 79 | 69 |
| 4 | coder (live, qwen3.8:27b) | off | 2 | 76.9 | 83.5 | 21.5 | 20.0 | 24.5 | 17.5 | 53 | 26 |

## Per transcript (s1 / s2)

| Label | Model, run | s1 | s2 | Main fault |
|---|---|---|---|---|
| E | Nano low, 1 | 99 | 99 | Q4 never says the f-string would raise the same KeyError |
| D | Nano low, 2 | 98 | 99 | same Q4 omission |
| A | Nano high, 1 | 99 | 98 | long hand-rolled Q1 parser; Q2 omits the timezone TypeError |
| C | Nano high, 2 | 99 | 98 | same as A |
| H | Nano-noprompt low, 1 | 98 | 98 | one Q2 example gives the wrong result |
| F | Nano-noprompt low, 2 | 92 | 93 | Q5 `render` breaks with its own earlier `load()` fix |
| G | coder, 2 | 89 | 91 | Q2 falsely says the timezone TypeError is swallowed |
| B | coder, 1 | 78 | 76 | `parse_duration` expects the unit before the number, so `2h` raises and `h2` parses; repeated in Q5 |

## Reading

- **Nano is very consistent here:** the four prompted runs average 98.5 to 99.0 each and passed 39/39 every time.
- **The live build had a real failure.** Run 1 passed 10/19 parser tests in both Q1 and Q5. In the 12-04 A/B the same
  build went 4 for 4 with no failed checks and scored 95.25. Against that score Nano's lead would be about 3.5 points
  (different scorers, so only a rough guide).
- **The gap clears the noise, narrowly:** 15.25 points against a within-build spread of 13.
- **High thinking buys nothing on this thread:** 98.5 vs 98.75 at low, for 1.3× the wall time. Use low.
- **Prompt lift is +3.5** at low (Judgment +2.0). Correctness + Adherence is +0.75, under the thread's pre-registered
  +4, because both builds are near the ceiling.
- **Cost:** 84 s vs 26 s per session (3.2×), and about 54 GB on the GPU against about 17 GB for the live base.
- **Two live builds failed today.** The architect round, also on Ollama 0.40.25, saw the live qwen4 build return an empty
  answer. They use different runners (llama.cpp and MLX). Two events do not prove a regression, but neither build
  failed this way in its 12-04 A/B on 0.40.21.

## Finalist

**Update 2026-12-21:** the A/B was run and the verdict is Drop (`2026-12-21-coder-nano-ab.md`). The notes below are from
before it.

`coder-mistral5` at think low, to an n ≥ 4 A/B against `coder`. Before it:

1. Done 2026-12-21: the live `coder` was rerun 4 times and passed every check (`2026-12-21-live-rerun.md`). The parser
   failure looks like an outlier, so 95.25 (12-04 A/B) is a fairer bar than 83.5.
2. Decide how much wall time the role can afford. At 3.2×, the pass signal needs an explicit wall-time limit.
3. Consider a `coder` arm with thinking on, to separate "Nano is better" from "thinking helps".
