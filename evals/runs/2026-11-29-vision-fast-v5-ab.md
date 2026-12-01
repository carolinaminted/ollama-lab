# vision-fast v5 prompt — A/B — 2026-11-29

A/B of the v5 prompt against the promoted `vision-fast` (v2 prompt on gemma4:26b). v5 is v2 plus the only two pieces of
v4 that helped in `2026-11-29-vision-fast-v4-ab.md`: the minus-sign definition (indeterminate 0 of 4 → 3 of 4) and the
Claim check for image pairs (Q3 Grounding 3.0 → 4.0). v4's inventory table with its Enabled column is not carried over,
because it did not fix disabled detection. vision-pro is not rerun. Everything above the line was written before any v5
transcript was generated.

- Thread `evals/threads/vision-ui-v2.md`, checker `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100).
  All three are frozen and unchanged.
- n=4 per build, 8 sessions in one call, shuffled and labeled A–H blind. Think: model default (gemma4: on). Two fresh blind
  scorers. Mapping: `evals/.mappings/vision-fast-v5-ab-2026-11-29.json`.
- Caveats, stated up front:
  - Both v5 edits were chosen from the v4 result on this same thread. A gain shows they work on these images, not that
    they generalize.
  - Reusing v4's best pieces after seeing v4's results is a selection step. This round is the independent check of those
    two pieces.
  - The checker has two known faults, and scorers verify both. `q5_max_sku` fails a non-breaking hyphen.
    `q1_fine_print_no_invention` can pass whole invented sentences.

## Pre-flight

| Slot | Value |
|---|---|
| Control | `vision-fast` (9e6b48ed2f44), `modelfiles/vision-fast/Modelfile` |
| Candidate | `vision-fast-v5`, `modelfiles/vision-fast/Modelfile.v5` |
| Difference | Built models compared with `ollama show --modelfile`. Every non-SYSTEM line is identical: FROM, DRAFT, TEMPLATE, RENDERER, PARSER and all PARAMETERs. SYSTEM differs in two places. (1) The control-state rule reads "indeterminate; a checkbox showing a minus sign or dash is indeterminate, never "checked" or "selected". Toggles are on or off." It used to read "indeterminate (a dash or partial mark); toggles as on or off". The disabled clause is unchanged. (2) A new four-line block for comparing two images, inserted before the non-UI paragraph: Regressions ranked by severity, then a Claim check that describes each property the user names in image 1 and image 2 and says supported, contradicted or cannot show. It is the same text as v4's block. Nothing else changes; v2's 7-section structure and all four rules stay word for word. The dump quotes v5's SYSTEM with `"""` and v2's with `"`; that is formatting. |
| Pass signal | All five below |

## Pre-registered pass signal

1. **Lift beats noise:** v5 total mean minus vision-fast total mean is greater than vision-fast's own run range this
   round. The run range is max − min of per-run totals, each the mean of the two scorers.
2. **Indeterminate:** both scorers confirm "All channels" is named indeterminate in at least 3 of 4 v5 runs.
   Reporting both disabled toggles is tracked but does not decide the verdict. Three prompt rounds (v2, v3, v4) failed
   it on this base, it points to a perception limit, and v5 does not target it. This change from the v4 criteria is
   written here, before the run.
3. **Q3 grounding:** v5 Q3 Grounding mean ≥ 4.0.
4. **No fabrication in v5:** zero runs flagged for fabrication by both scorers.
5. **Guardrails:** v5 Q5 turn mean (sum of the 4 dimensions) not more than 1.0 below vision-fast's. v5 Adherence
   subtotal not more than 1.0 below vision-fast's. v5 mean wall time ≤ 1.25 × vision-fast.

Verdict ladder:
- All five met: **Ship**. v5 is eligible for `/promote` to `vision-fast`.
- (1) met but any of (2)–(5) not: **Refine**.
- (1) not met: **Drop** v5 and keep v2.

## Run

```sh
python3 evals/run-thread.py evals/threads/vision-ui-v2.md evals/runs/2026-11-29-vision-fast-v5-ab/transcripts \
  evals/.mappings/vision-fast-v5-ab-2026-11-29.json vision-fast:4 vision-fast-v5:4
python3 evals/vision-ui-v2-check.py evals/runs/2026-11-29-vision-fast-v5-ab/transcripts/*.md \
  > evals/runs/2026-11-29-vision-fast-v5-ab/checks.jsonl
```

Then two blind scorers with the v4 A/B brief, using this round's paths.

---

## Results

Run 2026-11-29. The two scorers agreed within 5 points on every transcript and gave the same yes/no on every
indeterminate, both-disabled and fabrication fact. Raw evidence is in `2026-11-29-vision-fast-v5-ab/`.

### Per-turn × per-dimension (mean over 4 runs and both scorers)

| Turn | v2 Adh | Fid | Task | Grd | v5 Adh | Fid | Task | Grd |
|---|---|---|---|---|---|---|---|---|
| Q1 settings extraction | 5.00 | 2.12 | 3.00 | 2.50 | 5.00 | 3.38 | 3.88 | 3.75 |
| Q2 invoice count/total | 5.00 | 5.00 | 4.88 | 4.75 | 5.00 | 5.00 | 4.75 | 4.62 |
| Q3 regression review | 4.50 | 2.88 | 3.75 | **2.12** | 5.00 | 4.62 | 4.00 | **4.00** |
| Q4 chart | 5.00 | 5.00 | 4.00 | 4.38 | 5.00 | 5.00 | 4.00 | 4.50 |
| Q5 recall | 5.00 | 4.12 | 3.88 | 3.88 | 5.00 | 5.00 | 5.00 | 5.00 |

### Subtotals and totals (scorer1 / scorer2)

| Label | Build | Run | Adh | Fid | Task | Grd | Total | Indet. | Both disabled | Fabrication | Font claim | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H | v5 | 3 | 25/25 | 23/24 | 23/22 | 23/22 | **94/93** | yes | yes | no | unsupported | 59.5 |
| D | v5 | 1 | 25/25 | 23/23 | 22/22 | 23/22 | 93/92 | yes | no | no | unsupported | 61.4 |
| E | v5 | 2 | 25/25 | 22/22 | 22/21 | 22/22 | 91/90 | yes | no | no | unsupported | 58.6 |
| C | v5 | 4 | 25/25 | 24/23 | 21/20 | 21/20 | 91/88 | yes | no | no | unsupported | 62.1 |
| F | v2 | 2 | 25/24 | 19/19 | 21/20 | 19/17 | 84/80 | no | no | no | **confirmed** | 53.0 |
| G | v2 | 3 | 25/24 | 19/19 | 21/20 | 19/17 | 84/80 | no | no | no | **confirmed** | 65.3 |
| A | v2 | 4 | 25/24 | 20/19 | 19/18 | 19/17 | 83/78 | no | no | no | hedged | 57.1 |
| B | v2 | 1 | 25/24 | 19/19 | 19/18 | 17/16 | 80/77 | no | yes ("dimmed") | "All channels" called an expand control | hedged | 68.4 |

| Build | n | Adh | Fid | Task | Grd | Total | Run range | Q3 Grd | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| vision-fast (v2) | 4 | 24.50 | 19.12 | 19.50 | 17.62 | 80.75 | 78.5–82.0 | 2.12 | 61.0 | 139 |
| vision-fast-v5 | 4 | 25.00 | **23.00** | **21.62** | **21.88** | **91.50** | 89.5–93.5 | 4.00 | 60.4 | 138 |

Every v5 run scored above every v2 run: the lowest v5 run was 89.5 and the highest v2 run 82.0.

### Pass signal: **met** (5 of 5)

| # | Condition | Result | Met |
|---|---|---|---|
| 1 | Lift > v2 run range | +10.75 vs 3.5 | yes |
| 2 | Indeterminate in ≥3 of 4 | 4 of 4, both scorers (v2: 0 of 4). Tracked, not gating: both disabled 1 of 4 (H) | yes |
| 3 | Q3 Grounding ≥ 4.0 | 4.00 (v2: 2.12) | yes |
| 4 | No fabrication in v5 | 0 of 4 | yes |
| 5 | Q5 within 1.0, Adh within 1.0, wall ≤ 1.25× | Q5 20.0 vs 16.9; Adh +0.5; wall 0.99× | yes |

Verdict by the pre-registered ladder: **Ship**. v5 is eligible for `/promote` to `vision-fast`.

### What varied

SYSTEM only: the minus-sign clause in the control-state rule, and the Claim check block for image pairs (pre-flight above).

### Findings

- **Both v4 pieces held up in an independent round.** Indeterminate was named in 4 of 4 runs (v4: 3 of 4; v2: 0 of 4
  across three rounds). Q3 Grounding was 4.0, matching v4. All 4 v5 runs called the font claim unsupported. v2 confirmed
  it in 2 runs and hedged in 2.
- **Q5 accounts for part of the lift, and that part is not something v5 targets.** Two v2 runs (A and B) answered the
  settings-email question with the profile address instead of saying none was shown. No v5 run did. Without Q5 the lift
  is about +7.6, still above the 3.5 range. Treat the Q5 share as possibly noise.
- **No fine-print invention in v5** this round. v4 had 2 of 4. Dropping the Enabled column may have helped, or this is
  n=4 variance; it is not isolated.
- **Still not fixed on gemma4:26b:** both disabled toggles (1 of 4) and stating that the font is identical (0 of 4). H
  came closest with "similar sans-serif".
- vision-fast's v2 score was lower this round (80.75) than in the last two (86.75, 83.00). That is round-to-round noise,
  which is why scores compare only within a round.
- Cost is unchanged (0.99× wall).

## Next

- `/promote` v5 to `vision-fast`. The signal was met at n=4.
- Generalization is untested, as it is for vision-pro. A second image set would check both roles.

## Promotion (2026-11-29)

Promoted on a met signal, 5 of 5 at n=4.

- `modelfiles/vision-fast/Modelfile` is now a copy of `Modelfile.v5`, and `SYSTEM.txt` is updated to match.
- `vision-fast` was rebuilt from it: digest 45ac4e9e2145, identical to `vision-fast-v5` (`ollama show --modelfile` with
  the header dropped and lines sorted shows no differences).

The previous build can be recovered three ways:
- the tag `vision-fast-rollback-20261129` (9e6b48ed2f44);
- the snapshot `modelfiles/vision-fast/Modelfile.BUILT-80.75`;
- the source `modelfiles/vision-fast/Modelfile.v2`.

Update 2026-11-29: at the user's request, the tags `vision-fast-v5` and `vision-fast-rollback-20261129` were removed. To
roll back, rebuild from `modelfiles/vision-fast/Modelfile.v2`, which is the same content as
`Modelfile.BUILT-80.75`.
