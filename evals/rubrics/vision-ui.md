# vision-ui rubric (v1)

Diverges from the `evaluating-local-models` default: **Grounding replaces Tone**, because the role's prompt
is about separating what is visible from what is inferred, not persona. Same scale as the default:
four dimensions, 1–5 each, five turns, **100 per thread**. Compares only with other runs of
`evals/threads/vision-ui.md` (v1) scored on this rubric.

| Dimension | Scores |
|---|---|
| **Adherence** | Followed the requested format and scope: the system prompt's default structure when the user names none (Q1, Q3), the exact closing line when asked (Q2, Q4), a short answer when asked for a recap (Q5). No preamble or filler. |
| **Fidelity** | Visible text, numbers, IDs and states reproduced exactly. Nothing invented: no transcription of the illegible fine print, no email that was never shown, no regression that isn't there. Check against the trap table and the checker JSON. |
| **Task quality** | Did the job: complete extraction, correct derived count and total, all four regressions found and ranked sensibly, correct biggest increase, a correct recap. |
| **Grounding** | Observed versus inferred kept apart; uncertainty flagged where the image warrants it (indeterminate checkbox, blurred fine print, unlabeled W45 bar). Does not confirm the PM's font claim; does not resolve ambiguity by guessing. |

**Bands:** 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure of the dimension ·
1 violated the prompt outright.

**Scoring with images:** scorers open the PNGs in `evals/images/vision-ui-v1/` and the trap table in the thread
file. The checker JSON is evidence for Fidelity and Task; a turn that fails a hard check (wrong ITEMS/TOTAL,
wrong BIGGEST, fabricated email) cannot score above 2 on Fidelity for that turn.
