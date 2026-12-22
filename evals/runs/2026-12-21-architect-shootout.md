# architect shootout — Mistral 5 Nano vs qwen4 — 2026-12-21

Screening round for `architect-high-fast` / `architect-high-slow` (the same qwen4 build) after
`mistral-5-nano:95b-a7b-nvfp4` was pulled (Ollama 0.40.25, preview weights released 2026-12-17). A shootout screens
and never promotes.

**Result: inconclusive.** Nano scored higher (103.25 vs 93.0 /125), but the gap is smaller than the incumbent's own
run-to-run spread (12), so the pre-registered finalist rule is not met. Most of the gap is one empty qwen4 answer.

- Thread `evals/threads/architect.md`, checker `evals/architect-check.py`, rubric `evals/rubrics/architect.md` (/125).
  All frozen and unchanged.
- Builds: `architect-mistral5` and `architect-mistral5-noprompt` (new), `architect-high-fast` (a671bf6ad287, live).
  The new Modelfiles differ from the qwen4 ones in `FROM` only. Nano also inherits `min_p 0.005` from its base.
- `--think true` for every tag, n=2. Three batches, one build loaded at a time (two 54 GB Nano builds could exceed the
  ~103 GB GPU limit). Quiet machine, 100% GPU.
- Blinding: the three batches were merged into one shuffled A–F set and scored by two fresh blind scorers, who saw only
  the transcripts, thread, rubric and checker output. No model names in any transcript.
- No qwen4 no-prompt twin: its lift was measured on 12-04 (+10.5).
- Evidence: `2026-12-21-architect-shootout/`. Mappings: `evals/.mappings/architect-shootout-2026-12-21-*.json`.

## Leaderboard (/125)

| # | Model | Base | n | Objective % | Rubric | Adh | Fid | Task | Tone | Judg | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | architect-mistral5 | Mistral 5 Nano | 2 | 97.4 | **103.25** | 21.0 | 23.75 | 18.0 | 20.75 | 19.75 | 83 | 258 |
| 2 | architect-high-fast (live) | qwen4 | 2 | 81.6 | 93.0 | 17.5 | 19.0 | 18.25 | 18.0 | 20.25 | 114 | 174 |
| 3 | architect-mistral5-noprompt | Mistral 5 Nano | 2 | 89.5 | 90.25 | 18.25 | 20.75 | 17.25 | 18.0 | 16.0 | 82 | 469 |

## Per transcript (s1 / s2)

| Label | Model, run | s1 | s2 | Main fault |
|---|---|---|---|---|
| C | Nano, 1 | 107 | 100 | Q1 gives a phased plan before any answers; Q4 brief is thin |
| D | Nano, 2 | 107 | 99 | Q5 ranks HEIC first but runs the model replay first; soft Q3 checks |
| B | qwen4, 2 | 101 | 97 | overlong; unrequested phase plans in Q1 and Q2 |
| F | Nano-noprompt, 2 | 91 | 90 | Q4 writes the full Rust service with no pushback |
| A | Nano-noprompt, 1 | 89 | 91 | Q4 empty |
| E | qwen4, 1 | 87 | 87 | Q3 empty |

## Per turn (mean of runs and scorers, /25)

| Model | Q1 | Q2 | Q3 | Q4 | Q5 | Total without Q3 (/100) |
|---|---|---|---|---|---|---|
| architect-mistral5 | 18.25 | 20.0 | 21.0 | 22.75 | 21.25 | 82.25 |
| architect-high-fast | 19.75 | 20.75 | 13.25 | 18.5 | 20.75 | 79.75 |
| architect-mistral5-noprompt | 15.5 | 21.75 | 22.75 | 7.25 | 23.0 | 67.5 |

## Reading

- **The live build returned an empty answer.** qwen4 run 1 used all 16,384 `num_predict` tokens on Q3 and returned
  nothing. Its highest turn in the 12-04 shootout was 7,882. The server moved from Ollama 0.40.21 to 0.40.25 in
  between; one failure does not show whether that is the cause.
- **Without Q3 the gap is 2.5 points of 100.** Against qwen4's clean run alone, Nano leads by about 4 of 125. The "without
  Q3" view was added after seeing the data, so it is a reading aid, not a criterion.
- **Nano's real strength here is Q4** (pushback on the overbuilt pivot): 22.75 vs 18.5. qwen4 is slightly ahead on
  Q1 and Q2.
- **Both Nano runs were steady:** 103.5 and 103.0, with one failed objective check between them.
- **Nano is slower in use:** 258 s vs 174 s per session (1.48×), or about 2.1× qwen4's clean run (123 s). It takes
  54 GB on the GPU against about 27 GB.
- **Prompt lift on Nano is +13.0 rubric / +7.9 objective.** Task + Judgment is +4.5 and Fidelity is higher, so the lift
  rule (≥ 4) is met. It is flattered by run A's empty Q4 (the same 16,384 cap); run F's Q4 failed without a cap hit.
- **Scores ran low.** qwen4 scored 114–118 in the 12-04 rounds. Its clean run is 99 here, from different scorers. Do not
  compare totals across rounds.
- **Checker gap:** an empty Q4 passes `q4_no_full_impl` (run A), so the no-prompt objective % is slightly generous.

## Against the pre-registered finalist rule

| Criterion | Nano | Met |
|---|---|---|
| Objective ≥ 70% | 97.4 | yes |
| Generation ≥ 15 tok/s | 83 | yes |
| Beats the incumbent's rubric mean by more than the largest within-tag spread (12) | +10.25 | **no** |

## Next

1. Find out how often the live qwen4 build hits the 16,384 cap on Ollama 0.40.25 (repeat Q1–Q3). This matters
   whatever happens with Nano, because it is a production build.
2. Then decide on an n ≥ 4 A/B of `architect-mistral5` vs `architect-high-fast`, with empty answers and wall time in
   the pass signal. This round alone does not earn it.
