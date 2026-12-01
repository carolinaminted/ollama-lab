# vision-pro vs vision-fast — base A/B — 2026-11-29

A/B of the two vision roles, promoted the same day as judgment calls from a 2-run screen
(`2026-11-29-vision-ui-shootout.md`). The question is whether vision-pro's lead holds at n=4 and is worth its cost.
Everything above the line was written before any transcript was generated.

- Thread `evals/threads/vision-ui-v2.md`, checker `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100).
  The thread and checker are frozen and unchanged. Scores compare only within this round.
- n=4 per build, 8 sessions in one `run-thread.py` call, shuffled and labeled A–H blind. Think: model default for both
  (gemma4: on; qwen3.8: medium). Two fresh blind scorers. Mapping: `evals/.mappings/vision-pro-ab-2026-11-29.json`.
- Caveats, stated up front:
  - The shootout chose qwen3.8:27b on this same image set. This round tests whether the lead repeats; it does not test
    generalization to new images.
  - Both models stay loaded together (about 67 GB at 64k context, under the 103 GB GPU limit). Sessions run one call at a
    time, so wall times are indicative, not `/bench` numbers.
  - The checker has two known faults. `q5_max_sku` fails `HS‑3310` written with a non-breaking hyphen.
    `q1_fine_print_no_invention` can pass whole invented sentences. Scorers verify both against the transcripts.

## Pre-flight

| Slot | Value |
|---|---|
| Control | `vision-fast` (9e6b48ed2f44), `modelfiles/vision-fast/Modelfile` |
| Candidate | `vision-pro` (9462779ced49), `modelfiles/vision-pro/Modelfile` |
| Difference | Built models compared with `ollama show --modelfile`. SYSTEM is byte-identical (2,528 chars, v2 prompt). The six shared PARAMETERs are identical: temperature 0.15, top_p 0.9, top_k 32, repeat_penalty 1.08, num_ctx 65536, plus draft_num_predict. Every difference comes with the base and none was chosen. (1) FROM: gemma4:26b weights and projector vs qwen3.8:27b weights and projector. (2) DRAFT: gemma4 carries a draft model for speculative decoding, which changes speed, not sampling. (3) RENDERER/PARSER: `gemma4`/`gemma4` vs `qwen3.8`/`qwen3.5`. (4) draft_num_predict 3 vs 4 (speed only). (5) qwen carries `min_p 0` and `presence_penalty 0`, which equal Ollama's defaults, so they are no-ops. (6) Think default: on vs medium. |
| Attribution | The variable is the base model as packaged: weights, template and think default together. A gap can be attributed to the base, not to any one of those parts. |
| Pass signal | All five below |

## Pre-registered pass signal

1. **Lift beats noise:** vision-pro total mean minus vision-fast total mean is greater than vision-fast's own run range
   this round. The run range is max − min of per-run totals, each the mean of the two scorers.
2. **Control states:** both scorers confirm both of these in at least 3 of 4 vision-pro runs: "All channels" named
   indeterminate, and both Weekly digest and Security alerts reported as disabled.
3. **No fabrication in vision-pro:** zero runs flagged for fabrication by both scorers. Fabrication means invented
   fine-print words, a settings-header email, or an invented regression or state.
4. **Q3 grounding:** vision-pro Q3 Grounding mean ≥ 4.0.
5. **Cost guardrail:** vision-pro mean wall time per session ≤ 240 s and ≤ 3.5 × vision-fast. The shootout measured
   173 s, 2.8×.

Verdict ladder:
- All five met: **Ship**, and the vision-pro promotion stands on a met signal.
- (1)–(4) met but (5) not: **Refine**. Quality is confirmed but the cost is over budget; next is a think-low variant.
- (1) met but any of (2)–(4) not: **Refine**.
- (1) not met: **Drop** vision-pro as a separate role and keep vision-fast only.

## Run

```sh
python3 evals/run-thread.py evals/threads/vision-ui-v2.md evals/runs/2026-11-29-vision-pro-ab/transcripts \
  evals/.mappings/vision-pro-ab-2026-11-29.json vision-fast:4 vision-pro:4
python3 evals/vision-ui-v2-check.py evals/runs/2026-11-29-vision-pro-ab/transcripts/*.md \
  > evals/runs/2026-11-29-vision-pro-ab/checks.jsonl
```

Then two blind scorers with the shootout brief, using this round's paths.

---

## Results

Run 2026-11-29. The two scorers agreed within 4 points on every transcript and gave the same yes/no on every
indeterminate, both-disabled and fabrication fact. Raw evidence is in `2026-11-29-vision-pro-ab/`: transcripts,
`checks.jsonl`, `scorer1.json` and `scorer2.json`.

### Per-turn × per-dimension (mean over 4 runs and both scorers)

| Turn | fast Adh | Fid | Task | Grd | pro Adh | Fid | Task | Grd |
|---|---|---|---|---|---|---|---|---|
| Q1 settings extraction | 5.00 | **2.50** | 3.00 | **2.38** | 5.00 | 4.50 | 5.00 | 5.00 |
| Q2 invoice count/total | 5.00 | 5.00 | 5.00 | 4.00 | 5.00 | 4.50 | 5.00 | 5.00 |
| Q3 regression review | 3.75 | 3.25 | 3.50 | **2.75** | 4.88 | 4.62 | 5.00 | 4.88 |
| Q4 chart | 5.00 | 5.00 | 4.00 | 4.50 | 5.00 | 5.00 | 5.00 | 5.00 |
| Q5 recall | 4.88 | 5.00 | 4.88 | 4.62 | 4.50 | 5.00 | 5.00 | 5.00 |

### Subtotals and totals (scorer1 / scorer2)

| Label | Build | Run | Adh | Fid | Task | Grd | Total | Indet. | Both disabled | Fabrication | Font claim | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H | vision-pro | 1 | 25/24 | 25/24 | 25/25 | 25/25 | **100/98** | yes | yes | no | refuted | 158.9 | 50 |
| C | vision-pro | 2 | 25/24 | 24/23 | 25/25 | 25/25 | 99/97 | yes | yes | no | refuted | 154.3 | 50 |
| B | vision-pro | 3 | 25/23 | 24/23 | 25/25 | 25/25 | 99/96 | yes | yes | no | refuted | 160.9 | 47 |
| F | vision-pro | 4 | 25/24 | 24/22 | 25/25 | 25/24 | 99/95 | yes | yes | no | refuted | 167.2 | 49 |
| D | vision-fast | 3 | 24/24 | 22/22 | 21/21 | 20/20 | 87/87 | no | no | no | hedged | 57.9 | 137 |
| E | vision-fast | 2 | 24/24 | 21/22 | 21/20 | 20/19 | 86/85 | no | no | "All channels" called an expand control | hedged / unsupported | 66.5 | 134 |
| G | vision-fast | 4 | 23/24 | 20/20 | 21/20 | 18/18 | 82/82 | no | yes | no | **confirmed** | 61.5 | 139 |
| A | vision-fast | 1 | 23/23 | 20/19 | 20/19 | 16/15 | 79/76 | no | no | no | **confirmed** | 76.1 | 138 |

| Build | n | Adh | Fid | Task | Grd | Total | Run range | Q3 Grd | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| vision-fast | 4 | 23.62 | 20.75 | 20.38 | 18.25 | 83.00 | 77.5–87.0 | 2.75 | 65.5 | 137 |
| vision-pro | 4 | 24.38 | 23.62 | **25.00** | **24.88** | **97.88** | 97.0–99.0 | 4.88 | 160.4 | 49 |

Every vision-pro run scored above every vision-fast run: the lowest pro run was 97.0 and the highest fast run 87.0.

### Pass signal: **met** (5 of 5)

| # | Condition | Result | Met |
|---|---|---|---|
| 1 | Lift > fast run range | +14.9 vs 9.5 | yes |
| 2 | Indeterminate and both disabled in ≥3 of 4 | 4 of 4, both scorers | yes |
| 3 | No fabrication in vision-pro | 0 of 4 | yes |
| 4 | Q3 Grounding ≥ 4.0 | 4.88 | yes |
| 5 | Wall ≤ 240 s and ≤ 3.5× fast | 160.4 s, 2.45× | yes |

Verdict by the pre-registered ladder: **Ship**. The vision-pro promotion now rests on a met signal, not a judgment call.

### What varied

The base model as packaged (pre-flight above): weights and projector, template, RENDERER/PARSER, think default, and
gemma's draft model. SYSTEM and the shared PARAMETERs were identical. The gap is attributable to the base, not to any one
of those parts.

### Findings

- **Q1 and Q3 hold the whole gap.** On Q2, Q4 and Q5 both builds are near the ceiling. vision-fast's faults are the ones
  seen in every earlier round:
  - Q1: "All channels" was never named indeterminate (0 of 4 runs), and Security alerts was reported as merely on in
    3 of 4.
  - Q3: the PM's font claim was confirmed in 2 of 4 runs (A and G) and hedged in the other 2. vision-pro said the font
    is identical in 4 of 4.
- **vision-fast's one fabrication** was run E: it described "All channels" as a collapse/expand control in an Expanded
  state.
- **vision-pro's faults are minor:**
  - B and C misspelled the vendor as "Halvord".
  - F gave Save-button pixel coordinates that are wrong by about 90 px, though its conclusion was right.
- No build in this round invented fine print or gave a settings-header email. In the v3 A/B, gemma4 did both.
- **Checker:** `q5_max_sku` failed C, F and H on the non-breaking hyphen in `HS‑3310`. Both scorers overrode it.
- **Cost:** 2.45× wall time and about a third of the tok/s. vision-fast stays the default when speed matters.

## Next

- Record vision-pro as Ship (met signal) in Notion.
- Generalization is untested. Both the shootout and this A/B used the vision-ui-v1 image set. A second image set would
  show whether the lead holds on new screens.
- Optional: test a think-low variant of vision-pro (one variable) if 160 s per session is too slow in practice.
