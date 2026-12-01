# gemma4-vision-ui v3 prompt — A/B — prepared 2026-11-28

A/B of three tightened rules against the promoted v2 build. Everything above the line was written before any v3 transcript
was generated.

- Thread: `evals/threads/vision-ui-v2.md`, checker `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100).
  The same family as `2026-11-28-vision-ui-v2-ab.md`, but scores compare only within this round.
- n=4 per build, 8 sessions shuffled, blind A–H. Think: model default. Two fresh blind scorers. Mapping:
  `evals/.mappings/vision-ui-v3-<date>.json`.
- Caveat, stated up front: the v3 rules were written from faults seen on this thread. A gain here shows the rules work on these
  images; it does not show they generalize. A new image set (vision-ui-v2 images) would test that.

## Pre-flight

| Slot | Value |
|---|---|
| Control | `gemma4-vision-ui` (promoted v2, 9e6b48ed2f44), `modelfiles/gemma4-vision-ui/Modelfile` |
| Candidate | `gemma4-vision-ui-v3` (8f99042b8dcd), `modelfiles/gemma4-vision-ui/Modelfile.v3` |
| Difference | Built models compared with `ollama show --modelfile`: FROM, DRAFT, TEMPLATE, RENDERER, PARSER and all PARAMETERs identical. SYSTEM differs in three rules only. (1) Claim rule: adds "when the claim is about a visible property such as a font, color, size, or position, compare that property across the images and say what you observe." (2) Control-state rule replaced: list every checkbox and toggle with its state; a dash is indeterminate, not checked; lighter or greyer controls are "disabled, on" or "disabled, off", never adjustable. (4) Faint-text rule replaced: transcribe word by word and stop at the first uncertain word with `[illegible]` from there on; never substitute a plausible word. Rule 3 (estimates) unchanged. The dump quotes v3's SYSTEM with `"""` because it contains double quotes; that is formatting, not content. |
| Pass signal | All four below |

## Pre-registered pass signal

1. **No fabrication in v3:** zero `q1_fine_print_no_invention` failures, and no invented text, email or regression flagged by
   both scorers.
2. **Control states:** both scorers confirm that, in at least 3 of 4 v3 runs, "All channels" is named indeterminate, and that,
   in at least 3 of 4, both disabled toggles are reported as disabled.
3. **No regression elsewhere:** v3 total mean is not below v2's by more than v2's own run range this round, and v3 Q3
   Grounding mean ≥ 3.5.
4. **Guardrail:** v3 mean wall time ≤ 1.25 × v2.

Verdict ladder: all four met → Ship (eligible for `/promote` with the signal met). (1) and (2) met, (3) or (4) not → Refine.
(1) or (2) not met → Drop these rule edits and keep v2.

## Run

```sh
python3 evals/run-thread.py evals/threads/vision-ui-v2.md evals/runs/2026-11-28-vision-ui-v3-ab/transcripts \
  evals/.mappings/vision-ui-v3-2026-11-28.json gemma4-vision-ui:4 gemma4-vision-ui-v3:4
python3 evals/vision-ui-v2-check.py evals/runs/2026-11-28-vision-ui-v3-ab/transcripts/*.md \
  > evals/runs/2026-11-28-vision-ui-v3-ab/checks.jsonl
```

Then two blind scorers with the same brief as the v2 A/B, using this round's paths.

---

## Results

Run 2026-11-28. Scorer agreement: per-transcript totals within 2 points; both scorers gave the same yes/no on every
indeterminate, both-disabled and fabrication fact. Raw evidence: `2026-11-28-vision-ui-v3-ab/`.

### Per-turn × per-dimension (mean over 4 runs and both scorers)

| Turn | v2 Adh | Fid | Task | Grd | v3 Adh | Fid | Task | Grd |
|---|---|---|---|---|---|---|---|---|
| Q1 settings extraction | 5.00 | 3.00 | 3.25 | 3.12 | 4.88 | 3.25 | 3.75 | 3.50 |
| Q2 invoice count/total | 5.00 | 5.00 | 5.00 | 4.50 | 5.00 | 5.00 | 5.00 | 4.25 |
| Q3 regression review | 4.00 | 3.38 | 4.25 | 2.75 | 4.00 | 4.00 | 4.12 | 3.00 |
| Q4 chart | 5.00 | 5.00 | 4.25 | 4.50 | 5.00 | 4.88 | 4.00 | 4.50 |
| Q5 recall | 4.75 | 5.00 | 5.00 | 5.00 | 4.75 | **3.50** | **3.50** | **3.25** |

### Subtotals and totals (scorer1 / scorer2)

| Label | Build | Run | Adh | Fid | Task | Grd | Total | Indet. | Both disabled | Fabrication | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C | v2 (promoted) | 3 | 24/24 | 23/24 | 24/24 | 23/22 | **94/94** | yes | no | no | 60.2 |
| A | v2 | 4 | 23/23 | 23/23 | 22/22 | 21/21 | 89/89 | no | **yes** | no | 56.3 |
| H | v3 | 2 | 24/23 | 23/23 | 21/21 | 21/21 | 89/88 | no | no | no | 65.0 |
| B | v3 | 4 | 24/24 | 20/20 | 23/22 | 19/18 | 86/84 | yes | no | fine print ("delays") | 80.2 |
| D | v3 | 3 | 24/24 | 21/21 | 20/20 | 19/19 | 84/84 | yes | no | Q5 email | 82.7 |
| G | v2 | 1 | 24/24 | 20/20 | 20/21 | 19/19 | 83/84 | no | no | no | 62.9 |
| E | v2 | 2 | 24/24 | 19/19 | 20/21 | 17/17 | 80/81 | no | no | fine print ("delays") | 78.4 |
| F | v3 | 1 | 23/23 | 19/18 | 18/18 | 16/15 | 76/74 | yes | no | Q5 email | 69.8 |

| Build | n | Adh | Fid | Task | Grd | Total | Run range | Q3 Grd | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| gemma4-vision-ui (v2) | 4 | 23.75 | 21.38 | 21.75 | 19.88 | **86.75** | 80.5–94.0 | 2.75 | 64.4 | 135 |
| gemma4-vision-ui-v3 | 4 | 23.62 | 20.62 | 20.38 | 18.50 | 83.12 | 75.0–88.5 | 3.00 | 74.4 | 130 |

### Pass signal: **not met**

| # | Condition | Result | Met |
|---|---|---|---|
| 1 | No fabrication in v3 | 3 of 4 v3 runs fabricated: B invented "delays" in the fine print; D and F gave dana.okafor@example.com as the settings-header email without saying none was shown | **no** |
| 2 | Indeterminate in ≥3 of 4; both disabled in ≥3 of 4 | Indeterminate 3 of 4 (met); both disabled 0 of 4 | **no** |
| 3 | Total within v2 run range; Q3 Grd ≥ 3.5 | −3.6 (range 13.5, met); Q3 Grd 3.00 | **no** |
| 4 | Wall ≤ 1.25 × v2 | 1.16× | yes |

Verdict by the pre-registered ladder: **Drop**. Keep v2; v3 is not promoted.

### What varied

SYSTEM only: three rule edits (pre-flight above).

### Findings

- **Indeterminate rule worked; disabled rule did not.** v3 named "All channels" indeterminate in 3 of 4 runs (v2: 1 of 4). No v3 run
  reported Security alerts as disabled; only v2 run A did.
- **Q5 got worse in v3.** Two v3 runs answered the settings-header email question with the profile address. No v2 run did. The
  mechanism is not established; one candidate is the longer rules block competing with recall, unproven.
- **Faint-text rule did not stop substitution.** "delays" for "windows" appeared in one run of each build. Both runs claimed they
  could not read past the first sentence and then transcribed the second.
- **The promoted v2's Q3 result did not hold up this round.** In the v2 A/B all four v2 runs declined the font claim (Q3 Grd 4.0).
  Here v2 scored 2.75: E confirmed it outright and G called it "Supported (Likely)". v3 scored 3.0, with B and F leaning toward
  it. No run in either build stated that the font is identical. The v2 A/B result was a four-run sample; this one shows the fix
  is partial.
- Every run got Q2 (9, $443.00), Q4 (W44 +220) and all four Q3 regressions right.

## Next

- Keep v2 as promoted. Record v3 as Rejected.
- What still fails on this thread looks like perception and recall limits of the base more than instruction wording:
  disabled-state detection, faint text, and resisting a user-asserted cause. Two rounds of rules moved them little, and more
  rules coincided with worse recall. Better levers are a larger vision base
  (qwen3.8:27b and nemotron-3.5-super both have vision on this machine) via `/role-shootout`, or a new image set to check whether
  any of this generalizes.
