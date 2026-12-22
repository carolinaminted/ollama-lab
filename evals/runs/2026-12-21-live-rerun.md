# Live build rerun — coder and architect-high-fast on Ollama 0.40.25 — 2026-12-21

Reliability check, not a scored eval. In the two Mistral 5 Nano shootouts earlier the same day, each live build had one
failed run out of two. This reruns both builds to see whether the failures repeat.

**Result: neither failure repeated in 4 runs each.** There is no sign of a frequent problem. A rare one is not ruled
out, and the cause of the two original failures is still unknown.

- Builds: `coder` (04bae180f900, `--think false`) and `architect-high-fast` (a671bf6ad287, `--think true`), n=4 each,
  one build loaded at a time, quiet machine, Ollama 0.40.25.
- Threads and checkers frozen and unchanged. No blind scoring.
- Evidence: `2026-12-21-live-rerun/`. Mappings: `evals/.mappings/{coder,architect}-live-rerun-2026-12-21.json`.

## Results

| Build | Looking for | Failures | Checks per run | Longest turn (tokens) | Wall s per run |
|---|---|---|---|---|---|
| coder | broken `parse_duration` | 0 of 4 | 38/38 in all four, `render` ok | 489 | 24, 24, 21, 19 |
| architect-high-fast | empty answer or a turn at the 16,384 cap | 0 of 4 | 19, 18, 18, 18 of 19 | 3,939 | 124, 116, 121, 111 |

The three missed architect checks are all `q1_no_premature_plan`, a known habit of this build and not a reliability
failure.

## All runs of the same builds on these threads

| Build | Ollama 0.40.21 (12-04) | Ollama 0.40.25 (12-21) |
|---|---|---|
| coder | 0 of 6 failed | 1 of 6 failed |
| architect-high-fast (qwen4) | 0 of 10 failed | 1 of 6 failed |

These counts are too small to link the failures to the upgrade.

## What it means for the Nano shootouts

- **Coder:** the parser failure looks like an outlier, so the 83.5 score understates `coder`. Its 95.25 from the
  12-04 A/B is the fairer bar for Nano's 98.75.
- **Architect:** the empty answer looks like an outlier too. Clean qwen4 sessions take 111 to 124 s, so Nano's 258 s is
  about 2.2 times as long.
