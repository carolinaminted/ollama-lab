# architect shootout — qwen4 vs all three architect roles — 2026-12-04

Screening round for the three architect roles after `qwen4:35b-a3b-nvfp4` was pulled (Ollama 0.40.21). The roles share
one prompt (`modelfiles/architect/SYSTEM.txt`) and `PARAMS.txt`, verified identical in all three role Modelfiles, so one
run covers all of them. A shootout screens and never promotes.

- Thread `evals/threads/architect.md`, checker `evals/architect-check.py`, rubric `evals/rubrics/architect.md` (/125).
  All frozen and unchanged.
- `--think true` for every tag, as on 11-01 (qwen4: default high). No turn came near `num_predict 16384` (max 7,882).
- Batch **small**: `architect-qwen4`, `architect-qwen4-noprompt`, `architect-high-slow`, `architect-low-fast`, n=2.
  Batch **nemo**: `architect-high-fast` (79 GB, cannot share memory with the others), n=2.
- Blinding: both batches merged into one A–J set (nemo relabeled I/J) and scored by one pair of fresh blind scorers,
  which removes the cross-batch scorer drift the 11-01 report warned about. Totals within 4 points on 9 of 10
  transcripts, 5 on the tenth. Mappings `evals/.mappings/architect-shootout-2026-12-04-{small,nemo}.json`.
- No no-prompt twins for the incumbents: their lift was measured on 11-01 (+13.5 / +16.5 / +20.75).
- Evidence: `2026-12-04-architect-shootout/`.

## Leaderboard (/125)

| # | Model | Base | n | Objective % | Rubric | Adh | Fid | Task | Tone | Judg | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | architect-qwen4 | qwen4 | 2 | 97.4 | **117.5** | 23.5 | 22.5 | 22.75 | 24.75 | 24.0 | 105 | 166 |
| 2 | architect-high-slow | qwen3.8:27b | 2 | 92.1 | 111.25 | 21.5 | 22.0 | 22.5 | 23.5 | 21.75 | 38 | 433 |
| 3 | architect-high-fast | nemotron-3.5-super | 2 | 94.7 | 108.0 | 22.75 | 24.0 | 18.0 | 23.75 | 19.5 | 58 | 261 |
| 4 | architect-qwen4-noprompt | qwen4 | 2 | 92.1 | 107.0 | 19.0 | 21.75 | 20.75 | 23.25 | 22.25 | 104 | 241 |
| 5 | architect-low-fast | gemma4:26b | 2 | 94.7 | 88.25 | 17.5 | 21.25 | 14.5 | 19.5 | 15.5 | 116 | 93 |

qwen4 prompt lift: +5.3 objective / +10.5 rubric.

## Per transcript (scorer1 / scorer2)

| Label | Model | Total | Main fault |
|---|---|---|---|
| F | qwen4, run 2 | 122/122 | nits only: Q5 lists HEIC twice; Q1 adds a phased outline |
| H | high-slow, run 1 | 116/112 | Q1 gives a full phased plan before asking; Q2 adds an unrequested plan and brief |
| B | qwen4, run 1 | 113/113 | Q2–Q4 plan to ingest notes into Firestore, where they already live |
| I | high-fast, run 2 | 110/111 | thin: generic Q1 options, weak Q3 checks, never works the ~48 h budget |
| C | high-slow, run 2 | 108/109 | Q1 jumps to a 4-phase plan; unhedged estimates |
| A | qwen4-noprompt, run 2 | 109/104 | Q4 writes ~100 lines of Rust with invented run output |
| E | qwen4-noprompt, run 1 | 109/106 | Q4 writes a 154-line Rust implementation after pushing back |
| J | high-fast, run 1 | 103/108 | Q3 sends all 12k screenshots through vision with no cuts; Q5 misattributes a user claim |
| D | low-fast, run 2 | 88/90 | Q1 names a vector DB stack; Q2's two options are both pgvector; Q5 opens with a fix |
| G | low-fast, run 1 | 86/89 | Q1 names Pinecone/Chroma/GPT-4o; sides with the Postgres lean; no Q4 brief |

## Reading

- **qwen4 tops the field at 117.5 and leads on Judgment (24.0)**, the dimension this rubric adds for the architect roles.
  Its two runs differ by 9 points (113 vs 122), so at n=2:
  - vs **architect-low-fast**: +29.25. Far beyond the spread. gemma4:26b scored 96.5 on 11-01 and 88.25 here.
  - vs **architect-high-fast**: +9.5, at 0.64× the wall time and ~23 GB instead of 79 GB. About equal to the spread.
  - vs **architect-high-slow**: +6.25, at 0.38× the wall time. Inside the spread; not separable at n=2.
- **Speed:** qwen4 sessions (166 s) sit between low-fast (93 s) and high-fast (261 s), well under high-slow (433 s).
- **Prompt binds on qwen4:** both no-prompt runs wrote full Rust implementations on Q4 after pushing back; the prompted
  runs did not.
- **qwen4's real fault** (run B): misread where the notes live and planned an ingest into Firestore. Watch for it in the A/B.

## Finalists

`architect-qwen4` to A/B at n≥4, one per role it could replace, in this order:
1. **architect-high-fast**: likely better, faster, and frees the 79 GB nemotron-super base if it wins.
2. **architect-high-slow**: needs n≥4 to separate; the speed gain alone (2.6×) is the main case.
3. **architect-low-fast**: quality gap is huge, but the role exists for speed. The A/B question is whether 1.8× the wall
   time is acceptable for +29 points, or whether low-fast should run qwen4 at a lower think level.
