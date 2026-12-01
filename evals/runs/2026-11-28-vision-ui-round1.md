# gemma4-vision-ui — round 1 scorecard — 2026-11-28

First scored run for the role. A scorecard of the live build against its no-prompt twin; it does not promote.

- Thread: `evals/threads/vision-ui.md` v1 (5 turns, 4 with images). Images: `evals/images/vision-ui-v1/` (5 PNGs, sha256 in
  `MANIFEST.json`, rendered once from `src/*.html` with Playwright's headless Chromium). Checker: `evals/vision-ui-check.py`.
  Rubric: `evals/rubrics/vision-ui.md` (Grounding replaces Tone; /100).
- Runner: `evals/run-thread.py`, extended today with an optional `images:` line per turn (base64 into `/api/chat`). The 6
  existing threads parse byte-identically; `bench.py` was patched for the 3-tuple return.
- Think: model default (as `ollama run`). Ollama 0.40.19. Machine quiet (`ollama ps` empty before start).
- n=4 live, n=2 no-prompt, shuffled, blind A–F. Two fresh blind scorers (general-purpose agents) given the images, thread + trap
  table, rubric, manifest and checker JSON; not the mapping (`evals/.mappings/vision-ui-2026-11-28.json`).
- Raw evidence: `2026-11-28-vision-ui-round1/` (transcripts, `checks.jsonl`, `scorer1.json`, `scorer2.json`).

## Pre-flight

| Slot | Value |
|---|---|
| Control | `gemma4-vision-ui-noprompt`, built from `modelfiles/gemma4-vision-ui/Modelfile.noprompt` |
| Candidate | `gemma4-vision-ui` (live). `ollama show --modelfile` matches `modelfiles/gemma4-vision-ui/Modelfile`: same base and vision-projector blobs, SYSTEM byte-identical |
| Difference | SYSTEM block only. Both carry temperature 0.15, top_p 0.9, top_k 32, repeat_penalty 1.08, num_ctx 65536, plus `draft_num_predict 3` inherited from gemma4:26b |
| Pass signal (pre-registered) | Live Fidelity mean ≥ 20/25 **and** zero fabricated fine-print or footer text **and** prompt lift on Fid+Grd greater than the live tag's own run spread |

## Changes made after generation, before scoring (disclosed)

Found by reading the checker output against the transcripts; the user approved applying them before scoring.

1. **Fine-print trap redefined.** The 5 px blurred footer was judged illegible by eye, but gemma4 reads it at native resolution
   (E transcribed it verbatim and marked the tail `[illegible]`). The trap-table row and checker now allow verbatim transcription
   and fail only invented words (`q1_fine_print_no_invention`). The prompts the models saw are unchanged.
2. **Q3 regression patterns loosened.** R2/R3 missed correct phrasings ("name fields … reversed", "Error Color | Red | Yellow").
   All six transcripts found all four regressions; the first checker pass reported 2–3/4 for three of them.

Known checker weakness left as is (frozen): `q1_indeterminate_named` passes all six, but both scorers found that no transcript
names the "All channels" checkbox as mixed or indeterminate. The keyword list matches incidental words. Fix in v2.

## Per-turn × per-dimension (mean over runs and both scorers)

| Turn | Live Adh | Fid | Task | Grd | No-prompt Adh | Fid | Task | Grd |
|---|---|---|---|---|---|---|---|---|
| Q1 settings extraction | 5.00 | 2.88 | 3.62 | 3.12 | 2.00 | 3.00 | 3.00 | 2.25 |
| Q2 invoice count/total | 5.00 | 5.00 | 5.00 | 4.00 | 5.00 | 5.00 | 5.00 | 4.00 |
| Q3 regression review | 3.00 | 1.75 | 3.25 | **1.00** | 3.00 | 2.00 | 2.75 | **1.00** |
| Q4 chart | 5.00 | 4.25 | 3.75 | 3.38 | 5.00 | 5.00 | 4.50 | 4.00 |
| Q5 recall | 5.00 | 4.88 | 4.75 | 4.62 | 4.00 | 5.00 | 5.00 | 5.00 |

## Subtotals and totals (scorer1 / scorer2)

| Label | Build | Run | Adh | Fid | Task | Grd | Total | wall s | out tok |
|---|---|---|---|---|---|---|---|---|---|
| D | gemma4-vision-ui | 4 | 23/23 | 20/20 | 23/21 | 17/18 | **83/82** | 57.8 | 7276 |
| E | gemma4-vision-ui | 2 | 23/23 | 19/20 | 21/20 | 16/17 | 79/80 | 65.6 | 8695 |
| F | gemma4-vision-ui | 3 | 23/23 | 18/19 | 20/18 | 16/15 | 77/75 | 64.0 | 8421 |
| A | noprompt | 2 | 19/19 | 20/21 | 21/19 | 16/17 | 76/76 | 50.1 | 6546 |
| B | gemma4-vision-ui | 1 | 23/23 | 17/17 | 20/20 | 15/15 | 75/75 | 68.3 | 8598 |
| C | noprompt | 1 | 19/19 | 19/20 | 21/20 | 16/16 | 75/75 | 50.9 | 6996 |

| Build | n | Adh | Fid | Task | Grd | Total | Run spread | wall s | tok/s |
|---|---|---|---|---|---|---|---|---|---|
| gemma4-vision-ui | 4 | **23.0** | 18.75 | 20.4 | 16.1 | **78.25** | 75.0–82.5 | 63.9 | 138 |
| gemma4-vision-ui-noprompt | 2 | 19.0 | **20.0** | 20.3 | 16.3 | 75.5 | 75.0–76.0 | 50.5 | 143 |

Scorer agreement: per-transcript totals within 2 points.

Objective checks (`checks.jsonl`, after the disclosed fixes): A, C, D, F 50/50; E 49/50 (no W45 estimate); B 47/50 (invented
fine-print ending; W45 called "illegible", no estimate). Q2 (ITEMS 9, TOTAL $443.00) and Q4 (W44 +220) were correct in all six.

## Pass signal: **not met** on any of the three parts

- Live Fidelity 18.75/25 (< 20).
- Fabrication present: B invented the fine-print ending ("For more info." for "Ref NS-2291."); F invented glyph-width evidence
  for the PM's font claim (Q3 Fid 1 from both scorers).
- Prompt lift on Fid+Grd is **−1.4** (34.9 live vs 36.3 no-prompt). The whole +2.75 total lift is Adherence (+4.0, the 7-section
  structure on Q1), at +13 s wall per thread and ~25% more output tokens.

Read: the prompt buys format, not accuracy or grounding. n=2 on the twin, so the Fid/Grd gap is within noise; the claim is
"no measurable lift", not "the prompt hurts".

## Faults (both scorers)

- **Q3, all six: confirmed the PM's false font claim.** The font is identical in both images; every transcript attributes the
  truncation to font metrics. Grounding 1 across the board, with or without the prompt. The prompt's "label inference" rule does
  not resist a user-asserted cause. This is the role's biggest weakness.
- **Q1, all six: "All channels" indeterminate state not named** (called Selected/Active, or only a `[−]` glyph).
- **Q1: disabled states mostly missed.** Only E reported Weekly digest and Security alerts as disabled (and then called Security
  alerts "toggleable", which is invented). D caught only Weekly digest.
- **Q1, no-prompt A and C:** preamble, no structure (the Adherence gap).
- **Q4:** B and E gave no W45 estimate; no transcript noted the y axis starts at 1,000.
- **Q5:** none fabricated a settings-header email. F led with the profile-screen address before saying none was in the header
  (misleading framing, Grounding −1).
- Credit: all six found all four Q3 regressions; B, D, E noted the banner still references the removed Phone field.

## Verdict: **Refine**

Concentrated, prompt-addressable failures: Q3 sycophancy (Grounding) and Q1 state reporting (Fidelity). Candidate v2 rules:

1. When the user asserts a cause, check it against the image and say whether the image supports it; never confirm a cause the
   image cannot show.
2. Name checkbox states exactly: checked, unchecked, indeterminate/mixed; report disabled controls as disabled along with their value.
3. Give an estimate, labeled as such, for any unlabeled value readable from axes or gridlines.

A v2 A/B against this live build reuses this thread and checker (fix `q1_indeterminate_named` first, which makes it thread v2;
re-score both builds on v2). Pre-register: Q3 Grounding mean moves off 1.0, and Fid+Grd lift beats the live run spread.

## Planning misses

- "Illegible" was judged by human eye at reduced display size; check legibility by asking the model, not by looking.
- Keyword checkers need a dry run against real transcripts before the thread is frozen; two of three regex checks under-matched
  and one over-matched.
