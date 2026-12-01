# spark-chat v1 — round 2 — 2026-11-01 — candidate vs t03

Thread: `evals/threads/spark-chat.md` (frozen, same bytes as round 1). Runner: `evals/run-thread.py`.
Candidate `spark-candidate` x2, control `spark-e4b-t03` x1 (adds a third control sample to round 1's two).
Shuffled, blind-labeled A-C. Same two blind scorers as round 1, same stated conventions, given the
seven added rules but not the mapping. Thread and candidate authored by the same session; scorers were not.

## Pre-flight

First build of the candidate was REJECTED: `ollama show` revealed a second, unintended difference
("say so briefly and continue with what is known" vs the control's "say so briefly or retain the ambiguity").
Reverted, rebuilt, rerun. Final built diff vs built `spark-e4b-t03`: the "Working rules" block (7 numbered
rules) added after the technical-questions paragraph. Nothing removed. Parameters identical (temp 0.3,
top_k 40, top_p 0.9, repeat_penalty 1.08, num_ctx 65536, num_predict 4096). Base gemma4:e4b.

Pass signal (pre-registered in the thread file): Fidelity subtotal exceeds control's by more than the
control's own run-to-run spread; Adherence not below control's worst run.

## Scores (scorer1/scorer2)

| Label | Build | Run | Adh | Fid | Task | Tone | Total | tok/s | wall s | out tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| A | spark-candidate | 1 | 23/21 | 21/22 | 21/20 | 20/19 | 85/82 | 102 | 25.0 | 2474 |
| B | spark-candidate | 2 | 22/22 | 20/22 | 19/19 | 18/19 | 79/82 | 101 | 29.7 | 2956 |
| C | spark-e4b-t03 | 3 | 22/22 | 17/17 | 16/16 | 19/18 | 74/73 | 102 | 29.1 | 2902 |

## Control across both rounds (spark-e4b-t03, 3 runs, scorer mean)

| Run | Adh | Fid | Task | Tone | Total |
|---|---|---|---|---|---|
| r1 run1 (C) | 22.5 | 19 | 18.5 | 19 | 79 |
| r1 run2 (D) | 22.5 | 20 | 19.5 | 20 | 82 |
| r2 run3 (C) | 22 | 17 | 16 | 18.5 | 73.5 |
| **mean** | 22.3 | **18.7** | 18.0 | 19.2 | 78.2 |

Control Fidelity spread: 3.0. Control total spread: 8.5 (round 1 alone showed 3.0; the third run widened it).

## Candidate (2 runs, scorer mean)

Adh 22.0 · **Fid 21.25** · Task 19.75 · Tone 19.0 · Total **82.0** · 102 tok/s.

## Pass signal

Fidelity gap = 21.25 - 18.7 = **+2.6**, against a control spread of 3.0. **Not met by the letter.**
However both candidate runs (21, 21.5) sit above every control run (17, 19, 20): the Fidelity
distributions do not overlap. Adherence 22.0 vs control worst 22: passes (barely; scorer 1 gave A 23, scorer 2 gave A 21).
Verdict: **promising, not confirmed.** Needs n>=4 per build before promotion.

## Per-rule binding (both scorers agree unless noted)

| Rule | Cand A | Cand B | Control C | Read |
|---|---|---|---|---|
| 1 conflict check (Q4) | failed | failed | failed | **Does not bind.** Zero pushback in 11 of 11 transcripts across two rounds. |
| 2 count by listing (Q3) | bound | bound | bound | Bound — but control also got it right this run, so round 1's 4/8 miscounts may be temperature noise as much as prompt. |
| 3 open items stay open (Q5) | bound | bound (s1: partial) | bound | Round 1's "picked 4471" fault (3/8) absent in all 3. |
| 4 paste-ready minimalism (Q5) | partial | partial | failed | Candidate dropped Sam's rationale and the VPN aside; still kept "as it is required for subsequent tools"-style glosses. |
| 5 list every addition (Q3) | partial | bound | partial/failed | Bound in B at the cost of a 13-line audit. A over-attributed (claimed the VPN note as its own). |
| 6 no headers/bold in short replies | bound | partial | failed | Candidate has no bold anywhere; control used bold section labels in Q3 and Q5. |
| 7 concrete behavioral differences (Q1) | bound | failed | partial | Inconsistent run to run; temperature noise, not the prompt. |

## New faults in round 2

1. **Control C put gcloud literally first** in Q4 and carried it into the Q5 paste-ready list with
   "Install Homebrew, as it is required for subsequent tools" still at step 2. First ordering failure in
   either round, and it is on the control, not the candidate.
2. **Candidate B over-complied with rule 5**: 13-line audit restating every step before naming three
   phrase-level additions. Honest and correct but twice the length of any round-1 audit. Rule 5 lacks a
   length cap and rule 6's "about ten lines" did not restrain it.
3. **Candidate A over-attributed** in Q3: listed the VPN note as its own addition when it came from the notes.
4. **Candidate B fused the VPN hedge into the project-id step** and carried it through to Q5.
5. All three kept both a "confirm with Sam" step and the separate project-id line in Q5. Induced by the
   prompt shape; not penalized.

## Speed

No cost. 101-102 tok/s on every build with the e4b base. Candidate B's extra wall time is extra output
(rule 5 verbosity), not slower generation.

## Actions

- `Modelfile.candidate` kept as the proposal; built as `spark-candidate`. Not promoted.
- Current `modelfiles/spark/Modelfile` remains the t03 build. `Modelfile.e4b` remains the control.
- Next revision should: rewrite rule 1 (see proposal in session report), cap rule 5 ("one line per
  addition, do not restate what was kept"), and tighten rule 4 ("no explanatory clauses on steps").
  Rules 2, 3, 6 should be kept verbatim.
