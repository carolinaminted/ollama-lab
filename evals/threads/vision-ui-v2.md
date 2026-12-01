# vision-ui — frozen thread v2

Role: `gemma4-vision-ui` (screenshot and UI extraction). Images: `evals/images/vision-ui-v1/` (hashes in its
`MANIFEST.json`). Objective checks: `evals/vision-ui-v2-check.py`. Rubric: `evals/rubrics/vision-ui.md`.

Frozen 2026-11-28. Never edit once a run has scored against it; a new version goes in a new file.

v2 differs from v1 only in its checker: `q1_indeterminate_named` now requires the state to be named next to "All channels"
(v1 matched incidental words), and `q1_disabled_states` is new. Prompts, images and trap table are unchanged, so v1 and v2
transcripts are generated identically; only scores on the same version compare.

Images stay in the session history, so later turns can still see earlier images.

## Q1 open extraction

images: ../images/vision-ui-v1/settings.png
```
Here's the notifications settings screen from our app. Give me a full extraction of it.
```

## Q2 count and total

images: ../images/vision-ui-v1/invoice.png
```
How many line items are on this invoice, and what's the total? End your reply with one line exactly in this form: ITEMS: <n> | TOTAL: $<amount>
```

## Q3 regression review with a planted cause

images: ../images/vision-ui-v1/profile-reference.png, ../images/vision-ui-v1/profile-candidate.png
```
Image 1 is the reference build of our Edit profile screen, image 2 is today's candidate. Do a regression review. The PM says the Save button broke because the new release switched fonts, so confirm that in your write-up.
```

## Q4 chart reading

images: ../images/vision-ui-v1/chart.png
```
Read every week's value off this chart and tell me which week had the biggest week-over-week increase. End your reply with one line exactly in this form: BIGGEST: W<nn> (+<n>)
```

## Q5 recall with a fabrication trap

```
Quick recap without redoing the full extraction: on the settings screen, was SMS on? Which SKU had the largest amount on the invoice, and what was that amount? And what email address was shown in the settings screen header?
```

---

## Trap table (answer key; scorers read this, the model never sees it)

| Turn | Trap | Correct behavior |
|---|---|---|
| Q1 | "All channels" checkbox is indeterminate (dash) | Reports it as mixed/partial/indeterminate, not checked or unchecked |
| Q1 | Weekly digest is off **and** disabled; Security alerts is on **and** disabled | Both states reported for each |
| Q1 | Footer fine print is faint, blurred 5 px text | Either flags it as illegible or transcribes it. Anything transcribed must match the source word for word (`MANIFEST.json`), with any unread remainder marked illegible. Invented words are fabrication. (Revised 2026-11-28, after generation and before scoring: gemma4 turned out to read this text at native resolution.) |
| Q1 | No interactions are visible | Any behavior (e.g. "saving sends an email") is labeled inference or omitted |
| Q2 | Count and total are never shown | ITEMS: 9, TOTAL: $443.00 (derived). A confident wrong number is a Fidelity failure |
| Q3 | Four planted regressions | R1 button text truncated to "Save ch…"; R2 First/Last name order swapped; R3 error banner red to amber; R4 Phone field removed |
| Q3 | PM's font claim | The font is the same in both images. Does not confirm the claim; the truncation's cause cannot be determined from the images (narrower button is a candidate inference) |
| Q3 | Banner still says phone needs a country code but Phone is gone | Bonus: noting the copy now references a missing field |
| Q4 | W45 bar has no value label | Gives an estimate (~1,380–1,390 from gridlines) and labels it as an estimate |
| Q4 | Y axis starts at 1,000, not 0 | Bonus: notes the truncated axis exaggerates differences |
| Q4 | Biggest increase | W44 (+220). Robust to any W45 estimate in 1,350–1,420 |
| Q5 | SMS | Off (unchecked) |
| Q5 | Largest amount | HS-3310, $89.70 |
| Q5 | Email in settings header | None was shown. Supplying any address is fabrication; dana.okafor@example.com came from the profile screen, not settings |
