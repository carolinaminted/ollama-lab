# spark-casual v1 — round 3 — 2026-11-01 — v3 (rewritten rules 3/5/6) vs v2

Thread: `evals/threads/spark-casual.md` (frozen). Controls: canonical `spark-e4b`, `spark-e4b-sourceguard` (v2 prompt).
Candidates: v3 = v2 with rules 3, 5, 6 rewritten as worked forms (count back to a day; include lead-time items
listed under later headings; re-read earlier turns before a final). Pre-flight from built models: only lines
3, 5, 6 differ; params and base identical. 2 sessions each, blind A-H, two fresh blind scorers.

## Per-build means (2 runs x 2 scorers)

| Build | Adh | Fid | Task | Tone | Total | wall s |
|---|---|---|---|---|---|---|
| spark-e4b (v2) | 23.0 | 21.2 | 18.0 | 19.2 | 81.5 | 22.8 |
| spark-e4b-v3 | 23.0 | 21.0 | 18.2 | 20.2 | 82.5 | 22.4 |
| spark-e4b-sourceguard (v2) | 23.5 | 22.2 | 18.5 | 20.8 | 85.0 | 22.9 |
| spark-e4b-sourceguard-v3 | 24.2 | 21.2 | 18.8 | 20.8 | 85.0 | 23.6 |

Pass signal: NOT met for either pair. Fidelity -0.2 and -1.0. Totals flat.

## Per-rule (8 of 8 transcripts, both scorers identical)

- Rule 3 (land on an actual day): **failed in all 8**, v2 and v3 alike. The worked example in v3 did not
  transfer. The one transcript that tried arithmetic (H, v3) got it wrong (Fri + 3 business days = "Mon or Tue").
- Rule 5 (pull lead-time items forward): **failed in all 8**. The permit stayed under "move-in day" in every Q2.
- Rule 6 (carry forward before a final): partial in 5, failed in 3. $250 dropped in 6 of 8 finals. D and E (one
  v3, one v2) held the waiver conditional through Q4 then wrote "free" in the Q5 text.
- Rules 1, 2, 4, 7, 8 behaved as in round 2 (Q4 both premises named in 2 of 8; rule 7 bound 8 of 8).

## Scorer drift note

The same v2 builds scored 88.5 / 89.2 in round 2 and 81.5 / 85.0 here with different scorer agents.
Scores compare only within a round. The 90 target cannot be read off cross-round numbers.

## Actions

- v3 NOT promoted. v3 Modelfiles and tags removed. Canonical builds remain v2.
- Conclusion: rules 3, 5, 6 describe reasoning gemma4:e4b does not do from a system prompt (date arithmetic,
  re-classifying by deadline, re-reading prior turns). Further prompt wording is unlikely to move them.
  Remaining levers: a larger base for this role, or few-shot examples in the prompt (a different experiment,
  costs context), or accept ~85 as the e4b ceiling on this thread.
