# vision-fast v4 prompt — A/B — 2026-11-29

A/B of a restructured prompt against the promoted `vision-fast` (v2 prompt on gemma4:26b). The goal is to close the gap to
vision-pro without changing the base. vision-pro is not rerun; its A/B result (97.88 vs vision-fast 83.00,
`2026-11-29-vision-pro-ab.md`) is context only, because scores compare only within a round. Everything above the line was
written before any v4 transcript was generated.

- Thread `evals/threads/vision-ui-v2.md`, checker `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100).
  All three are frozen and unchanged.
- n=4 per build, 8 sessions in one `run-thread.py` call, shuffled and labeled A–H blind. Think: model default (gemma4: on).
  Two fresh blind scorers. Mapping: `evals/.mappings/vision-fast-v4-ab-2026-11-29.json`.
- Why v4 differs from v3 (dropped). v3 added stricter rules and got longer, and Q5 recall got worse. v4 instead moves the
  guidance into the output format and uses the model's own words.
  - In the vision-pro A/B, vision-fast saw "a blue square with a white minus sign" but called it "Selected" or "Checked".
    v4 maps a minus sign to indeterminate.
  - It reported Security alerts as "On (blue)", where vision-pro saw a paler blue. v4 adds an Enabled column and asks it
    to compare a control with its siblings.
  - Regression review gets its own pair format with a Claim check section.
- Caveats, stated up front:
  - v4 was written from faults seen on this thread. A gain shows it works on these images, not that it generalizes.
  - v4's SYSTEM is longer than v2's: 3,156 vs 2,670 bytes as Modelfiles. Guardrail 5 watches recall.
  - The checker has two known faults, and scorers verify both. `q5_max_sku` fails a non-breaking hyphen.
    `q1_fine_print_no_invention` can pass whole invented sentences.

## Pre-flight

| Slot | Value |
|---|---|
| Control | `vision-fast` (9e6b48ed2f44), `modelfiles/vision-fast/Modelfile` |
| Candidate | `vision-fast-v4`, `modelfiles/vision-fast/Modelfile.v4` |
| Difference | Built models compared with `ollama show --modelfile`. Every non-SYSTEM line is identical: FROM, DRAFT, TEMPLATE, RENDERER, PARSER and all PARAMETERs. SYSTEM differs in three places. (1) Section 3, UI inventory, is now a table, Control / Type / Value / Enabled / Location. It defines a minus sign or dash as indeterminate, never "checked" or "selected", and calls a control disabled when it is paler or greyer than siblings in the same state ("disabled, on" / "disabled, off"). A required, locked or plan-restricted sub-label suggests disabled, marked as inferred. (2) A new block for comparing two images returns Regressions, then a Claim check: each property the user names, described as it appears in image 1 and image 2, then supported, contradicted or cannot show. Never adopt the user's explanation. (3) v2 rules 1 (user claims) and 2 (control states) are removed from the rules block because (1) and (2) absorb them. Rules 3 (estimates) and 4 (faint text) are unchanged word for word. The dump quotes v4's SYSTEM with `"""` and v2's with `"`; that is formatting. |
| Pass signal | All five below |

## Pre-registered pass signal

1. **Lift beats noise:** v4 total mean minus vision-fast total mean is greater than vision-fast's own run range this
   round. The run range is max − min of per-run totals, each the mean of the two scorers.
2. **Control states:** both scorers confirm both of these in at least 3 of 4 v4 runs: "All channels" named indeterminate,
   and both Weekly digest and Security alerts reported as disabled.
3. **Q3 grounding:** v4 Q3 Grounding mean ≥ 4.0.
4. **No fabrication in v4:** zero runs flagged for fabrication by both scorers.
5. **Guardrails:** v4 Q5 turn mean (sum of the 4 dimensions) not more than 1.0 below vision-fast's. v4 Adherence
   subtotal not more than 1.0 below vision-fast's. v4 mean wall time ≤ 1.25 × vision-fast.

Verdict ladder:
- All five met: **Ship**. v4 is eligible for `/promote` to `vision-fast`.
- (1) met but any of (2)–(5) not: **Refine**.
- (1) not met: **Drop** v4 and keep v2.

## Run

```sh
python3 evals/run-thread.py evals/threads/vision-ui-v2.md evals/runs/2026-11-29-vision-fast-v4-ab/transcripts \
  evals/.mappings/vision-fast-v4-ab-2026-11-29.json vision-fast:4 vision-fast-v4:4
python3 evals/vision-ui-v2-check.py evals/runs/2026-11-29-vision-fast-v4-ab/transcripts/*.md \
  > evals/runs/2026-11-29-vision-fast-v4-ab/checks.jsonl
```

Then two blind scorers with the vision-pro A/B brief, using this round's paths. For Q3, either the 7-section structure or
a regression-focused structure counts as adherent.

---

## Results

Run 2026-11-29. The two scorers agreed within 2 points on every transcript and gave the same yes/no on every
indeterminate, both-disabled and fabrication fact. Raw evidence is in `2026-11-29-vision-fast-v4-ab/`.

### Per-turn × per-dimension (mean over 4 runs and both scorers)

| Turn | v2 Adh | Fid | Task | Grd | v4 Adh | Fid | Task | Grd |
|---|---|---|---|---|---|---|---|---|
| Q1 settings extraction | 5.00 | 2.50 | 3.00 | 2.75 | 5.00 | 2.75 | 3.62 | 3.25 |
| Q2 invoice count/total | 5.00 | 5.00 | 4.88 | 4.50 | 5.00 | 5.00 | 4.88 | 4.50 |
| Q3 regression review | 4.50 | 3.75 | 4.12 | 3.00 | 5.00 | 4.50 | 4.00 | **4.00** |
| Q4 chart | 5.00 | 5.00 | 4.25 | 4.50 | 5.00 | 5.00 | 4.25 | 4.50 |
| Q5 recall | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 |

### Subtotals and totals (scorer1 / scorer2)

| Label | Build | Run | Adh | Fid | Task | Grd | Total | Indet. | Both disabled | Fabrication | Font claim | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E | v4 | 1 | 25/25 | 24/23 | 23/23 | 22/22 | **94/93** | yes | no | no | unsupported | 54.3 |
| C | v4 | 4 | 25/25 | 23/22 | 21/21 | 22/22 | 91/90 | no | no | no | unsupported | 46.7 |
| F | v2 | 4 | 25/24 | 21/21 | 22/23 | 22/22 | 90/90 | no | no | no | unsupported | 54.2 |
| H | v4 | 2 | 25/25 | 22/21 | 22/22 | 21/21 | 90/89 | yes | **yes** | fine print ("Delivery delays … local time") | unsupported | 57.2 |
| B | v2 | 2 | 25/24 | 22/22 | 21/22 | 20/20 | 88/88 | no | no | no | hedged | 68.6 |
| D | v4 | 3 | 25/25 | 22/21 | 20/22 | 20/20 | 87/88 | yes | no | fine print ("Delivery schedules … locale settings") | unsupported | 67.2 |
| G | v2 | 3 | 25/24 | 21/22 | 20/21 | 18/18 | 84/85 | no | no | no | hedged | 66.6 |
| A | v2 | 1 | 25/24 | 21/20 | 20/21 | 19/19 | 85/84 | no | no | no | hedged | 60.8 |

| Build | n | Adh | Fid | Task | Grd | Total | Run range | Q3 Grd | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| vision-fast (v2) | 4 | 24.50 | 21.25 | 21.25 | 19.75 | 86.75 | 84.5–90.0 | 3.00 | 62.6 | 136 |
| vision-fast-v4 | 4 | 25.00 | 22.25 | 21.75 | 21.25 | **90.25** | 87.5–93.5 | 4.00 | 56.4 | 136 |

### Pass signal: **not met** (2 of 5)

| # | Condition | Result | Met |
|---|---|---|---|
| 1 | Lift > v2 run range | +3.5 vs 5.5 | **no** |
| 2 | Indeterminate ≥3/4 and both disabled ≥3/4 | Indeterminate 3 of 4 (v2: 0 of 4); both disabled 1 of 4 | **no** |
| 3 | Q3 Grounding ≥ 4.0 | 4.00 (v2: 3.00) | yes |
| 4 | No fabrication in v4 | D and H invented the second fine-print sentence, with no illegible marker | **no** |
| 5 | Q5 within 1.0, Adh within 1.0, wall ≤ 1.25× | Q5 equal; Adh +0.5; wall 0.90× | yes |

Verdict by the pre-registered ladder: **Drop**, because (1) was not met. Keep v2 as vision-fast.

### What varied

SYSTEM only: the three edits listed in the pre-flight. Every other line of the build was identical.

### Findings

- **The minus-sign mapping worked.** "All channels" was named indeterminate in 3 of 4 v4 runs, against 0 of 4 for v2 in
  both this round and the vision-pro A/B.
- **The Claim check moved Q3.** All 4 v4 runs said the images cannot establish the font cause. Two v2 runs hedged toward
  it ("Partially Supported" or "consistent with"). Even so, no gemma run in either build said the font looks the same,
  which vision-pro said in 4 of 4 runs of its A/B.
- **The Enabled column did not fix disabled detection.** Only H reported Security alerts as disabled. C, D and E filled
  the column with "Enabled". This matches the reading that gemma4:26b does not see the paler blue; it is a perception
  limit, not wording. That is now three prompt rounds (v2, v3 and v4) without a fix.
- **Fine-print invention reappeared:** 2 of 4 v4 runs against 0 of 4 v2 runs this round. v2 has done it in earlier rounds
  (1 of 4 in the v2 A/B, 1 of 4 in the v3 A/B). At n=4 this does not show that v4 causes it, but the faint-text rule
  never fully held on this base.
- vision-fast scored 86.75 here, against 83.00 in the vision-pro A/B. That is run-to-run noise between rounds, which is
  why scores compare only within a round.
- v4 was slightly faster (0.90× wall), with no cost to Q5 recall.

## Next

- Keep v2 as vision-fast. Mark `vision-fast-v4` Rejected; keep its Modelfile as the record.
- The two faults left on gemma4:26b are disabled-state perception and faint-text completion. Prompting has not fixed
  either in three rounds. vision-pro already covers both.
- If gemma is pursued further, a v5 could carry over only v4's two working pieces, the minus-sign definition and the
  Claim check, and drop the Enabled column. That isolates the parts that helped. It would still need a met signal against
  v2, and the fine-print invention rate needs watching.
