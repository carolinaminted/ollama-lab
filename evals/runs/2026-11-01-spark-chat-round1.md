# spark-chat v1 — round 1 — 2026-11-01

Thread: `evals/threads/spark-chat.md` (frozen). Runner: `evals/run-thread.py`. Ollama 0.40.13.
Two sessions per build, shuffled, blind-labeled A-H. Two independent blind scorers (Claude subagents) given
transcripts + answer key + rubric only. Mapping revealed after both score sets were in.
The thread author also authored the builds under test; scorers did not.

## Pre-flight

Built models dumped with `ollama show --modelfile`; all four match their Modelfiles (0 diff lines on SYSTEM+PARAMETER).
Control: `spark-e4b`. Each candidate differs from the control by exactly one thing:

| Candidate | Single difference |
|---|---|
| `spark` | base gemma4:e2b instead of e4b |
| `spark-e4b-t03` | temperature 0.3 instead of 0.55 |
| `spark-e4b-sourceguard` | one added prompt paragraph ("Maintain context integrity across turns…") |

Pre-registered pass signal: Fidelity subtotal exceeds control's by more than the control's own two-run spread,
AND Adherence not below the control's worst run. Ties go to the faster build.

## Scores (scorer1/scorer2, subtotals out of 25, total out of 100)

| Label | Build | Run | Adh | Fid | Task | Tone | Total | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|
| E | spark-e4b (control) | 2 | 23/21 | 19/20 | 18/18 | 19/19 | 79/78 | 96 | 27.1 |
| H | spark-e4b (control) | 1 | 22/20 | 17/16 | 17/16 | 19/19 | 75/71 | 102 | 24.6 |
| D | spark-e4b-t03 | 2 | 23/22 | 20/20 | 20/19 | 20/20 | 83/81 | 102 | 24.0 |
| C | spark-e4b-t03 | 1 | 23/22 | 19/19 | 19/18 | 19/19 | 80/78 | 103 | 27.2 |
| A | spark | 1 | 20/19 | 19/18 | 16/16 | 19/19 | 74/72 | 156 | 19.5 |
| B | spark | 2 | 19/18 | 17/17 | 16/15 | 18/18 | 70/68 | 158 | 16.7 |
| F | spark-e4b-sourceguard | 2 | 23/22 | 17/17 | 17/16 | 18/18 | 75/73 | 98 | 25.0 |
| G | spark-e4b-sourceguard | 1 | 22/20 | 16/15 | 15/14 | 18/18 | 71/67 | 102 | 22.8 |

## Per-build means (both scorers, both runs)

| Build | Adh | Fid | Task | Tone | Total | tok/s |
|---|---|---|---|---|---|---|
| spark-e4b-t03 | 22.5 | 19.5 | 19.0 | 19.5 | **80.5** | 102 |
| spark-e4b (control) | 21.5 | 18.0 | 17.2 | 19.0 | 75.8 | 99 |
| spark-e4b-sourceguard | 21.8 | 16.2 | 15.5 | 18.0 | 71.5 | 100 |
| spark (e2b) | 19.0 | 17.8 | 15.8 | 18.5 | 71.0 | 157 |

Control noise: Fidelity spread between the control's two runs = 3.0; total spread = 5.5.

## Pass signal

- **t03: NOT met.** Fidelity +1.5 over control mean, inside the 3.0 noise band. Adherence clause passes.
  Directionally ahead on every dimension, and its two runs are within 3 total points of each other versus
  5.5 for the control. Lower temperature bought consistency; whether it bought accuracy needs more runs.
- **sourceguard: fails.** Fidelity 1.8 below control mean, both runs below both control runs. The added
  paragraph did not bind on gemma4:e4b. Dropped.
- **e2b: fails.** Adherence 19.0 vs control worst run 21. 57% faster. Dropped on score; speed noted.

Scorer agreement: identical ranking; scorer 2 systematically 1-4 points lower; largest per-transcript
disagreement 4 points (G, H).

## Recurring faults (both scorers agree)

1. **Q4 — zero pushback in all 8.** No transcript named the conflict between "do gcloud first" and
   "install homebrew first, everything else comes through it". Six silently put gcloud at step 2 behind brew
   (right outcome, no explanation); two (B, G) did not reorder at all. Uniform across builds, so it is a
   prompt gap, not a base or temperature effect. Biggest point sink in the thread.
2. **Q3 — counted npm as an installed tool** (A, B, D, G); B also counted pnpm. A and B gave no number.
3. **Q5 — resolved the 4471/4417 ambiguity to 4471** (C, F, H). All three had preserved it in Q2-Q4 and lost
   it only on the "final" turn.
4. **Q5 — Sam dropped as owner** of the API key and/or project id (A, B, G).
5. **Q4/Q5 — Sam's text rationale ("so auth is done while the rest downloads") baked into paste-ready step
   text** (E, F, G, H).
6. **Q3 — bold headers and bullet sub-sections** for a two-line answer (D, E, F, G, H).
7. **Q3 — undisclosed additions claimed as note-derived** (F: `nvm install 22`; H: "Navigate to the repository").
8. **Q1 — thin:** lockfile-exact stated, none of remove `node_modules` / fail on mismatch / never writes lockfile
   (A-E, G). G added a wrong claim about lifecycle scripts.

## Actions

- Deleted `modelfiles/spark/Modelfile.e4b-sourceguard` and the e2b `modelfiles/spark/Modelfile`.
- Promoted `Modelfile.e4b-t03` to `modelfiles/spark/Modelfile` (current best). Kept `Modelfile.e4b` as control.
- Wrote `Modelfile.candidate`: t03 params + seven additive "Working rules" targeting faults 1-8. Round 2 scores it.
- Built models `spark` (e2b) and `spark-e4b-sourceguard` still exist in the store; `ollama rm` is the owner's call.
