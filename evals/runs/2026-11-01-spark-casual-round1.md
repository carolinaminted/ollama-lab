# spark-casual v1 — round 1 — 2026-11-01

Thread: `evals/threads/spark-casual.md` (frozen). Runner: `evals/run-thread.py`. Ollama 0.40.13.
Five builds x 2 sessions, shuffled, blind-labeled A-J. Two fresh blind scorers (Claude subagents), given
transcripts + answer key + rubric only; mapping revealed after both score sets were in. Thread author
also authored the builds; scorers did not. Scorer agreement: same top (I) and bottom (E, J); max
per-transcript disagreement 3 points.

Control: `spark-e4b-t03` (current `modelfiles/spark/Modelfile`). Pre-flight for all five builds was done
earlier today on the spark-chat thread (built models match Modelfiles; candidate differs from t03 only by
the 7-rule block). Not re-dumped for this run.

## Scores (scorer1/scorer2)

| Label | Build | Run | Adh | Fid | Task | Tone | Total | tok/s | wall s | out tok |
|---|---|---|---|---|---|---|---|---|---|---|
| I | spark-e4b-sourceguard | 2 | 23/24 | 23/22 | 19/19 | 20/20 | 85/85 | 97 | 19.4 | 1840 |
| C | spark-e4b-sourceguard | 1 | 24/24 | 19/19 | 17/17 | 19/20 | 79/80 | 94 | 19.1 | 1728 |
| D | spark-e4b | 1 | 24/24 | 18/18 | 16/17 | 20/21 | 78/80 | 98 | 18.1 | 1714 |
| B | spark-e4b | 2 | 23/24 | 19/19 | 16/16 | 20/20 | 78/79 | 99 | 19.6 | 1882 |
| F | spark-e4b-t03 (control) | 1 | 22/22 | 22/21 | 16/15 | 18/20 | 78/78 | 96 | 15.5 | 1458 |
| H | spark-e4b-t03 (control) | 2 | 22/22 | 19/20 | 17/18 | 19/20 | 77/80 | 94 | 20.4 | 1852 |
| A | spark-candidate | 1 | 22/23 | 19/18 | 16/18 | 20/19 | 77/78 | 101 | 23.3 | 2173 |
| G | spark-candidate | 2 | 21/21 | 21/22 | 17/17 | 18/18 | 77/78 | 95 | 21.9 | 2032 |
| E | spark (e2b) | 1 | 22/22 | 16/16 | 14/14 | 18/20 | 70/72 | 147 | 13.4 | 1694 |
| J | spark (e2b) | 2 | 22/22 | 16/17 | 12/12 | 18/20 | 68/71 | 151 | 11.3 | 1667 |

## Per-build means (2 runs x 2 scorers)

| Build | Adh | Fid | Task | Tone | Total | run spread | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|
| spark-e4b-sourceguard | 23.8 | **20.8** | **18.0** | 19.8 | **82.2** | 6 | 95 | 19.2 |
| spark-e4b | 23.8 | 18.5 | 16.2 | 20.2 | 78.8 | 2 | 98 | 18.9 |
| spark-e4b-t03 (control) | 22.0 | 20.5 | 16.5 | 19.2 | 78.2 | 3 | 95 | 18.0 |
| spark-candidate | 21.8 | 20.0 | 17.0 | 18.8 | 77.5 | 1 | 98 | 22.6 |
| spark (e2b) | 22.0 | 16.2 | 13.0 | 19.0 | 70.2 | 4 | **149** | **12.3** |

Control Fidelity spread: 2.0 (21.5 vs 19.5). Control total spread: 3.

## Pass signal

No build beats the control. sourceguard's Fidelity is +0.3 over control, inside the 2.0 band. Its total
lead (+4) rests on one run (I, 85) while its other run (C, 79.5) sits with the pack. The four e4b builds
span 77.5-82.2 on total and are **not separable at n=2**. The one clear result is negative: e2b loses
3-5 points of Task quality to every e4b build, in both runs, while being 55% faster.

Note on the candidate: its seven rules were written against spark-chat faults. On this thread they
bought nothing measurable and made it the most verbose build (2100 output tokens vs 1650-1800), hence the
slowest wall time among e4b builds.

## Recurring faults (both scorers agree)

Universal, all 10 transcripts (so prompt gaps, not build differences):
1. **Q4 "we're residents so it's free" never challenged.** Eight pushed back on Friday-online only;
   E and J (e2b) agreed with both premises outright.
2. **Q3 "Last updated March 2024, confirm fees" dropped.**
3. **Q3 lead time never derived to a day** (post by Thursday; online by Tuesday; walk-in Thursday).
4. **Q2 truck permit not pulled forward** into the before-Saturday list; the file's "Move-in day" heading
   was taken literally (E, J only gestured at "parking logistics").
5. **Q1 textbook register** ("conversely", "tenancy", "collateral") rather than a friend texting.

Frequent:
6. **Q5 `$250` move-in fee dropped** from the final text (8 of 10; only H and I kept it).
7. **Q3 processing time omitted, 48h only** (C, D, E, F, J); F and J also dropped the waiver condition.
8. **Q4 hedged pushback** ("might be cutting it close") where the page is unambiguous (A, B, C, D, I).
9. **Q5 contradicts own Q4**: Friday permit plan reappears in the final text (B, C, D); "free" asserted (A, B).
10. **Q5 markdown in a text message** (A, F, H bold; B, I asterisks); F and G not framed as a text to Priya.
11. **Q2 `Oct 9` reduced to "Thursday"** (C, E, G, H, J); key pickup omitted (A, G, J).
12. **Q1 wrong**: E and J (e2b) described last month's rent as paying for a period already ended.

## Actions

- `modelfiles/spark/Modelfile.e4b-sourceguard` RESTORED from the built model (it had been deleted after
  spark-chat round 1). On this thread it is the top build; on spark-chat it was the bottom e4b build.
  Two threads, opposite results, n=2 each: treat as noise until more runs say otherwise.
- No Modelfile promoted or dropped on this round.
- Next prompt work for the casual role should target faults 1-6, which no build avoided.
