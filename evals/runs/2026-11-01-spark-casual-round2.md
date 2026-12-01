# spark-casual v1 — round 2 — 2026-11-01 — v2 rules block on three builds

Thread: `evals/threads/spark-casual.md` (frozen, same bytes as round 1). Runner: `evals/run-thread.py`.
Three v1 builds and their v2 counterparts, 2 sessions each, shuffled, blind-labeled A-L. Two fresh blind
scorers given transcripts + answer key + rubric + the eight rules (not the mapping). Scorers agreed on
ranking; max per-transcript disagreement 4 points; per-rule tables identical.

## Pre-flight

Each v2 = its v1 prompt with one 10-line "Working rules" block inserted before the Tone line. Verified
from `ollama show` on the built models: +10 system lines, 0 removed, PARAMETER and FROM identical, all
three pairs. Single variable per pair.

Pass signal (pre-registered in thread): v2 Fidelity exceeds v1's by more than v1's own run spread, and
v2 Adherence not below v1's worst run.

## Scores (scorer1/scorer2)

| Label | Build | Run | Adh | Fid | Task | Tone | Total | tok/s | wall s | out tok |
|---|---|---|---|---|---|---|---|---|---|---|
| G | spark-e4b-sourceguard-v2 | 2 | 25/25 | 24/22 | 19/19 | 23/22 | 91/88 | 97 | 19.2 | 1806 |
| B | spark-e4b-sourceguard-v2 | 1 | 24/25 | 23/23 | 20/19 | 22/22 | 89/89 | 101 | 22.8 | 2129 |
| K | spark-e4b-v2 | 1 | 24/25 | 23/21 | 20/19 | 23/24 | 90/89 | 98 | 23.6 | 2252 |
| C | spark-e4b-v2 | 2 | 24/24 | 23/22 | 19/18 | 22/23 | 88/87 | 102 | 21.6 | 2141 |
| D | spark-e4b | 1 | 24/24 | 20/21 | 19/17 | 19/18 | 82/80 | 94 | 21.6 | 1983 |
| J | spark-e4b-sourceguard | 2 | 22/22 | 20/21 | 21/21 | 18/17 | 81/81 | 97 | 20.4 | 1931 |
| L | spark-e4b-sourceguard | 1 | 22/22 | 21/22 | 18/17 | 17/16 | 78/77 | 99 | 21.5 | 2058 |
| F | spark-e4b | 2 | 23/23 | 20/20 | 17/17 | 17/17 | 77/77 | 96 | 19.3 | 1802 |
| I | spark-v2 | 1 | 22/22 | 17/16 | 12/11 | 20/19 | 71/68 | 151 | 10.1 | 1491 |
| H | spark | 1 | 22/21 | 16/16 | 12/11 | 18/17 | 68/65 | 152 | 11.3 | 1678 |
| E | spark | 2 | 22/22 | 16/15 | 11/11 | 19/18 | 68/66 | 142 | 11.6 | 1593 |
| A | spark-v2 | 2 | 21/21 | 16/14 | 11/10 | 20/19 | 68/64 | 155 | 10.5 | 1399 |

## Per-pair result (means over 2 runs x 2 scorers)

| Pair | Adh | Fid | Task | Tone | Total | wall s | Pass signal |
|---|---|---|---|---|---|---|---|
| spark-e4b v1 | 23.5 | 20.2 | 17.5 | 17.8 | 79.0 | 20.5 | |
| spark-e4b v2 | 24.2 | **22.2** | 19.0 | **23.0** | **88.5** | 22.6 | **MET**: Fid +2.0 vs v1 spread 1.0; Adh 24.2 vs v1 worst 23 |
| sourceguard v1 | 22.0 | 21.0 | 19.2 | 17.0 | 79.2 | 21.0 | |
| sourceguard v2 | **24.8** | **23.0** | 19.2 | **22.2** | **89.2** | 21.0 | **Borderline**: Fid +2.0 equals v1 spread 2.0 (needs "more than"); Adh +2.8, Tone +5.2, total +10, no cost in speed |
| spark (e2b) v1 | 21.8 | 15.8 | 11.2 | 18.0 | 66.8 | 11.5 | |
| spark (e2b) v2 | 21.5 | 15.8 | 11.0 | 19.5 | 67.8 | 10.3 | **Not met**: Fid +0.0. Neutral. Slightly faster (fewer output tokens). |

Verdict: the rules block is a clear net positive on both e4b builds (+9.5 and +10 total, every dimension
flat or up, speed unchanged). It does nothing on e2b: the 2B base does not follow the rules and still agrees
with both false premises in Q4. e2b remains a pure speed play (150 tok/s, 10 s per thread vs 21 s).

## Per-rule binding on the v2 builds (both scorers identical)

| Rule | e4b-v2 (C, K) | sourceguard-v2 (B, G) | e2b-v2 (A, I) |
|---|---|---|---|
| 1 check settled claims, cover every part | partial / bound | bound / bound | failed / failed |
| 2 plain when source unambiguous | bound / partial | partial / bound | failed / failed |
| 3 durations into actual days | partial / partial | partial / partial | failed / failed |
| 4 pass along caveats | bound / bound | bound / partial | failed / failed |
| 5 sort by real deadline | partial / partial | partial / failed | failed / failed |
| 6 final keeps every amount/open item | partial / partial | partial / failed | failed / failed |
| 7 text is plain text to recipient | bound / bound | bound / bound | bound / bound |
| 8 sharp friend, everyday words | bound / bound | bound / bound | partial / partial |

What moved the score on e4b: rule 1 (Q4 now names both "free" and "Friday" in 3 of 4 runs; round 1 was
0 of 10), rule 4 (staleness caveat now passed on in 3 of 4; round 1 was 0 of 10), rule 8 (Tone +5).
What did not bind anywhere: rule 3 (no transcript in either round said "Thursday" or "Tuesday"), rule 6
(nobody carried "check your zone" into the final; only K and J kept the $250).

## New faults in round 2

- e2b: sycophantic one-line Q4 ("Sounds like a solid plan.", "That sounds good"); Q1 wrong on last month's
  rent in 3 of 4 e2b transcripts. Error compounding: E carries the Friday plan into the Priya text.
- Over-compliance with rule 5 on e4b: D (v1) and J (v1) invented a "by Thursday" bucket for insurance,
  electric, elevator; J (v1) duplicated the permit and shouted "**CRITICAL:**" in a text. Note these are v1
  transcripts, so it is base behavior, not the rule.
- Source-naming tic on v2 ("The page states", "Based on the city site"): reads as a rule being performed.
- Rule 3 "arithmetic in a few words" produced one garbled derivation (F, v1 e4b, "two-day window needed to
  post signs the day before"), so the base already struggles with this; the rule did not fix it.

## Actions

- Promoted v2 on all three: `modelfiles/spark/Modelfile` (e2b), `Modelfile.e4b`, `Modelfile.e4b-sourceguard`
  now carry the rules block. Canonical tags `spark`, `spark-e4b`, `spark-e4b-sourceguard` rebuilt from them.
  Temporary `-v2` tags removed.
- v1 prompts kept as `Modelfile.v1`, `Modelfile.e4b-v1`, `Modelfile.e4b-sourceguard-v1` (controls for the
  next round; not built).
- e2b v2 adopted for prompt parity across the family despite the neutral result; it costs nothing.
- Next prompt work: rewrite rule 3 as a worked form ("count back from the date: X needs N business days,
  so apply by <day>") and rule 6 as a checklist step ("before sending a final, re-read earlier turns for
  amounts and open items"). Keep 1, 2, 4, 7, 8 verbatim.
