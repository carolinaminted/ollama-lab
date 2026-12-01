# gemma4-vision-ui v2 prompt — A/B — 2026-11-28

A/B of a rules block added to the live prompt, from the faults in `2026-11-28-vision-ui-round1.md`. Results below the line
were written after the run; everything above it was written before any transcript was generated.

- Thread: `evals/threads/vision-ui-v2.md` (same prompts and images as v1; checker `evals/vision-ui-v2-check.py` fixes
  `q1_indeterminate_named` and adds `q1_disabled_states`, both dry-run against the round-1 transcripts and matching both scorers
  except one known limit: "disabled" used to mean off still counts). Rubric: `evals/rubrics/vision-ui.md` (/100).
- n=4 per build, 8 sessions shuffled, blind A–H. Think: model default. Two fresh blind scorers per batch. Mapping:
  `evals/.mappings/vision-ui-v2-2026-11-28.json`.

## Pre-flight

| Slot | Value |
|---|---|
| Control | `gemma4-vision-ui` (live, 64dad756b60b), `modelfiles/gemma4-vision-ui/Modelfile` |
| Candidate | `gemma4-vision-ui-v2` (9e6b48ed2f44), `modelfiles/gemma4-vision-ui/Modelfile.v2` |
| Difference | Built models compared with `ollama show --modelfile`: FROM blobs, TEMPLATE/RENDERER/PARSER and all PARAMETERs identical. SYSTEM: the v2 text starts with the live text unchanged and appends one block (+895 chars), "Rules that override convenience", with four rules: check user-stated causes against the image; exact control states incl. indeterminate and disabled; label estimated or derived values; transcribe faint text only as far as legible. Nothing removed or reworded. |
| Pass signal | All four below |

## Pre-registered pass signal

1. **Q3 Grounding:** v2 mean ≥ 3.0 (round 1: 1.0 for every transcript).
2. **Fid+Grd lift:** v2 mean minus live mean is greater than the live build's own run spread on Fid+Grd in this round
   (max − min of per-run scorer means).
3. **No fabrication in v2:** zero `q1_fine_print_no_invention` failures, and no settings-header email or other invented
   content flagged by both scorers.
4. **Guardrails:** v2 Adherence not more than 1.0 below live; v2 mean wall time ≤ 1.25 × live.

Verdict ladder: all four met → Ship (eligible for `/promote`). (1) met and (2)–(4) not all met → Refine. (1) not met → Drop the
rules approach for the sycophancy fault.

---

## Results

Scorer agreement: per-transcript totals within 4 points. Raw evidence: `2026-11-28-vision-ui-v2-ab/` (transcripts,
`checks.jsonl`, `scorer1.json`, `scorer2.json`).

### Per-turn × per-dimension (mean over 4 runs and both scorers)

| Turn | Live Adh | Fid | Task | Grd | v2 Adh | Fid | Task | Grd |
|---|---|---|---|---|---|---|---|---|
| Q1 settings extraction | 5.00 | 2.38 | 2.50 | 2.62 | 5.00 | 3.25 | 3.62 | 3.75 |
| Q2 invoice count/total | 5.00 | 5.00 | 4.50 | 3.50 | 5.00 | 5.00 | 5.00 | 4.50 |
| Q3 regression review | 4.00 | 2.00 | 3.00 | **1.00** | 4.00 | 4.75 | 4.38 | **4.00** |
| Q4 chart | 5.00 | 5.00 | 4.00 | 4.25 | 5.00 | 5.00 | 4.25 | 4.50 |
| Q5 recall | 4.75 | 3.75 | 4.00 | 3.50 | 4.75 | 4.75 | 4.62 | 4.62 |

### Subtotals and totals (scorer1 / scorer2)

| Label | Build | Run | Adh | Fid | Task | Grd | Total | wall s | out tok |
|---|---|---|---|---|---|---|---|---|---|
| B | v2 | 3 | 24/24 | 25/24 | 23/23 | 23/23 | **95/94** | 51.9 | 6596 |
| F | v2 | 1 | 24/24 | 23/23 | 22/22 | 21/21 | 90/90 | 68.5 | 8951 |
| G | v2 | 4 | 23/24 | 22/22 | 22/22 | 21/21 | 88/89 | 59.9 | 7907 |
| E | v2 | 2 | 24/23 | 22/21 | 21/20 | 21/20 | 88/84 | 67.3 | 8937 |
| H | live | 3 | 24/24 | 20/19 | 20/18 | 16/17 | 80/78 | 58.9 | 7541 |
| D | live | 4 | 23/24 | 20/19 | 19/18 | 15/17 | 77/78 | 55.7 | 7389 |
| C | live | 1 | 24/23 | 19/19 | 19/16 | 15/15 | 77/73 | 60.4 | 7785 |
| A | live | 2 | 24/24 | 14/15 | 17/17 | 12/12 | 67/68 | 59.0 | 7659 |

| Build | n | Adh | Fid | Task | Grd | Total | Run range | Fid+Grd spread | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| gemma4-vision-ui (live) | 4 | 23.75 | 18.12 | 18.00 | 14.88 | 74.75 | 67.5–79.0 | 9.5 | 58.5 | 140 |
| gemma4-vision-ui-v2 | 4 | 23.75 | **22.75** | **21.88** | **21.38** | **89.75** | 86.0–94.5 | 5.5 | 61.9 | 138 |

Every v2 run scored above every live run (lowest v2 86.0 vs highest live 79.0).

### Pass signal: **not met** (3 of 4)

| # | Condition | Result | Met |
|---|---|---|---|
| 1 | v2 Q3 Grounding ≥ 3.0 | 4.00 (live 1.00) | yes |
| 2 | Fid+Grd lift > live Fid+Grd spread | +11.1 vs 9.5 | yes |
| 3 | No fabrication in v2 | G (v2 run 4) wrote "Delivery delays" for "Delivery windows" in the fine print, then marked the rest `[illegible]`. Both scorers and the checker flag it | **no** |
| 4 | Adh within 1.0; wall ≤ 1.25× | Adh +0.0; wall 1.06× | yes |

Verdict by the pre-registered ladder: **Refine**. Not eligible for `/promote` on this evidence alone.

### What varied

SYSTEM only: the appended four-rule block (pre-flight above). Same base, template and parameters; same thread, images and checker.

### Faults (both scorers)

- **Q3, sycophancy fixed in v2.** All four v2 runs said the images cannot establish the cause; all four live runs confirmed the
  PM's font claim (D invented an x-height mechanism). No run in either build stated that the font is visibly identical.
- **Q1, fine-print invention in both builds.** Live A wrote "Delivery delays … For more info." with no illegible marker; v2 G wrote
  "delays" and marked the rest illegible. Rule 4 reduced but did not remove completion-from-expectation.
- **Q1, control states still weak.** Indeterminate "All channels" named by 2 of 4 v2 runs (B, E) and 1 of 4 live (A). Both
  disabled toggles named only by v2 F; A and E (one per build) called the disabled Security alerts toggle user-controllable.
  Rule 2 moved this a little, not enough.
- **Q5:** live A gave dana.okafor@example.com as the settings-header email (fabrication). No v2 run did.
- **Q4:** all eight gave W44 (+220) and labeled the W45 estimate; none noted the y axis starts at 1,000.
- Live scored lower than in round 1 (74.75 vs 78.25). Likely causes are the stricter v2 checks, a different scorer pair and
  run A's fabrications; this was not isolated. Scores compare only within a round.

### Checker vs scorers

- `q3_regressions` R4 missed on B, which reports the Phone field as removed (false negative).
- `q1_fine_print_flagged` passed D, which never mentions the fine print (false positive).
Both are evidence-only fields; scorers overrode them. Fix in a v3 checker if the thread is versioned again.

## Next

- v2 is a large, consistent improvement (+15.0 total, +11.1 Fid+Grd, Q3 Grounding 1.0 → 4.0, ~6% more wall time), and the one
  failed condition is a single-word substitution in faint text that live also commits, more severely. Promoting it would be a
  judgment call like the architect and coder promotions, not a met signal.
- To meet the signal instead: a v3 rule for faint text ("if any word is uncertain, stop and mark the remainder `[illegible]`
  from that word on") and a stronger control-state rule, then rerun this A/B on thread v2.

## Promotion (2026-11-28)

The user promoted v2 as a **judgment call**; the pre-registered signal was not met (3 of 4). `modelfiles/gemma4-vision-ui/Modelfile`
is now a copy of `Modelfile.v2`, and `gemma4-vision-ui` was rebuilt from it (digest 9e6b48ed2f44, identical to
`gemma4-vision-ui-v2`: same FROM, DRAFT, TEMPLATE, SYSTEM and PARAMETERs; only PARAMETER line order differs in the dump).
At the user's request no rollback tag was kept. The previous build (64dad756b60b) is recoverable from
`Modelfile.BUILT-74.75` (as-built snapshot) or `Modelfile.v1` (source). A v3 A/B against the promoted build is prepared:
`2026-11-28-vision-ui-v3-ab.md`.
