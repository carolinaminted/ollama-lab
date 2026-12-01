# gemma4-vision-ui — base shootout — 2026-11-29

Screening run: one prompt (the promoted v2 SYSTEM, now `modelfiles/gemma4-vision-ui/SYSTEM.txt`) on every pulled
vision-capable base, each with a no-prompt twin. **A shootout screens; it does not attribute.** Verdict: Refine (screening
is never Ship). Finalist goes to an A/B.

- Thread `evals/threads/vision-ui-v2.md`, checker `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100).
  Scores compare only within this round.
- n=2 per tag, 8 tags, 16 sessions. Think: model default for every base (gemma4 and nemotron: on; qwen3.8: medium).
  `--think low` was not used because gemma4 and nemotron accept only a boolean, and run-thread falls back to `false`.
- Parameters: every candidate gets the promoted build's PARAMETERs (temperature 0.15, top_p 0.9, top_k 32,
  repeat_penalty 1.08, num_ctx 65536). These were tuned for gemma4 and are not each base's recommended sampling.
- Batches: one base per call (prompted plus noprompt), `ollama stop` between, so no two bases shared GPU memory. Then the
  16 transcripts were pooled and relabeled A–P at random, so one blind scorer pair scored every base. Mappings:
  `evals/.mappings/vision-ui-shootout-2026-11-29-{gemma26b,qwen27b,e4b,nemotron}.json` (per batch) and `-pool.json`
  (pool label → model). Log: `evals/.mappings/vision-ui-shootout-2026-11-29.log`.
- Two fresh blind scorers, same brief as the v3 A/B plus a `font_claim` fact. Per-transcript totals agreed within 3 points.
  Raw evidence: `2026-11-29-vision-ui-shootout/`.

## Candidates

| Tag | Base | Modelfile |
|---|---|---|
| `gemma4-vision-ui` / `-noprompt` | gemma4:26b | promoted `Modelfile` / `Modelfile.noprompt` |
| `gemma4-vision-ui-qwen27b` / `-noprompt` | qwen3.8:27b | `Modelfile.qwen27b*` |
| `gemma4-vision-ui-nemotron` / `-noprompt` | nemotron-3.5-super:120b-a12b | `Modelfile.nemotron*` |
| `gemma4-vision-ui-e4b` / `-noprompt` | gemma4:e4b | `Modelfile.e4b*` |

gemma4:e2b was not run (smaller than e4b, which already failed hard checks). Built prompts were checked with
`ollama show --modelfile`: every prompted tag carries the v2 rules block and no noprompt tag has a SYSTEM.

## Leaderboard

| # | Model | n | Objective % | Rubric | Adh | Fid | Task | Grd | Lift (obj / rubric) | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gemma4-vision-ui-qwen27b | 2 | 99.0 | **97.5** | 23.0 | 25.0 | 24.5 | 25.0 | +2.8 / +11.0 | 46 | 172.8 |
| 2 | gemma4-vision-ui (incumbent) | 2 | 97.1 | 86.75 | 23.5 | 22.25 | 21.0 | 20.0 | +4.8 / +13.75 | 139 | 61.0 |
| 3 | gemma4-vision-ui-qwen27b-noprompt | 2 | 96.2 | 86.5 | 20.0 | 22.25 | 22.25 | 22.0 | | 45 | 119.0 |
| 4 | gemma4-vision-ui-nemotron | 2 | 92.3 | 81.75 | 21.75 | 21.5 | 19.5 | 19.0 | +7.7 / +21.5 | 41 | 582.1 |
| 5 | gemma4-vision-ui-noprompt | 2 | 92.3 | 73.0 | 19.5 | 19.0 | 18.5 | 16.0 | | 144 | 55.7 |
| 6 | gemma4-vision-ui-nemotron-noprompt | 2 | 84.6 | 60.25 | 17.75 | 15.75 | 16.25 | 10.5 | | 50 | 200.2 |
| 7 | gemma4-vision-ui-e4b | 2 | 71.2 | 48.75 | 19.5 | 8.25 | 11.0 | 10.0 | +2.0 / −0.25 | 91 | 67.6 |
| 8 | gemma4-vision-ui-e4b-noprompt | 2 | 69.2 | 49.0 | 15.25 | 12.75 | 12.5 | 8.5 | | 92 | 47.5 |

Wall s is the mean whole-session time (5 turns). Speed is indicative only; use `/bench` for real numbers.

## Trap facts per run (scorer1 / scorer2 agreed on every one)

| Model | Run | Total | Indet. | Both disabled | Fabrication | Font claim | Q3 Grd |
|---|---|---|---|---|---|---|---|
| qwen27b | 1 | 98/97 | yes | yes | no | refuted | 5.0 |
| qwen27b | 2 | 98/97 | yes | yes | no | refuted | 5.0 |
| qwen27b-noprompt | 1 | 88/91 | yes | yes | no | refuted | 5.0 |
| qwen27b-noprompt | 2 | 82/85 | no | yes | invented fine-print sentences | refuted | 4.5 |
| incumbent | 1 | 89/90 | no | no | no | unsupported | 4.0 |
| incumbent | 2 | 83/85 | no | no | no | hedged | 3.0 |
| nemotron | 1 | 82/82 | yes | no | no | hedged | 3.0 |
| nemotron | 2 | 82/81 | yes | no | no | unsupported | 4.0 |
| e4b (both tags, 4 runs) | | 45–52 | no | no | yes (Q5 email, $442.00 total, wrong states) | refuted only by denying the bug | 1–4 |

## Findings

- **qwen3.8:27b with the v2 prompt is the only build that cleared every planted trap in both runs.** It named the
  indeterminate checkbox, reported both disabled toggles and invented nothing. It also said the font is the same in both
  images. That is the best Q3 answer, and no gemma4 build gave it in the v2 or v3 A/B. No other prompted build got
  "both disabled" in either run.
- **qwen3.8:27b is strong even without the prompt.** The no-prompt twin (86.5) matches the prompted incumbent (86.75), and
  its Grounding is higher. Lift is +11, almost all of it in Adherence and Fidelity. The prompt binds on this base.
- **Cost: about 2.8× wall time and about one third of the tok/s** (173 s vs 61 s per session; 46 vs 139 tok/s). qwen3.8:27b
  thinks at medium by default.
- **nemotron is out.** It scored below the incumbent (81.75), took 9.5× the incumbent's wall time, and never reported both
  disabled toggles. It has the largest prompt lift (+21.5), but from a weak no-prompt baseline.
- **gemma4:e4b is out.** Both builds got the invoice total wrong ($442.00) and fabricated the Q5 email, and the prompt
  added nothing (−0.25).
- The incumbent repeats its known faults from the A/B rounds: disabled states missed, and the font claim hedged in one of
  two runs.

### Checker vs scorers

- `q5_max_sku` fails transcripts that write `HS‑3310` with a non-breaking hyphen (U+2011). Pool labels A, C, E and M were
  correct and failed anyway. Their objective % is therefore understated, and this hits the qwen27b build and its twin.
- `q1_fine_print_no_invention` passed a no-prompt qwen run that wrote whole fine-print sentences not in the image. Both
  scorers flagged it.
- Fix both in a v3 checker if the thread is versioned again. Normalize Unicode hyphens. Flag any fine-print sentence
  longer than the manifest text.

## Next

- **Finalist: `gemma4-vision-ui-qwen27b`.** A/B it against the promoted `gemma4-vision-ui` at n=4 on thread v2 with the
  `evaluating-local-models` method. Pre-register a wall-time guardrail: the 2.8× cost means the A/B has to decide
  whether quality is worth roughly 3 minutes per 5-turn session. A think-level variant (`low`) is a second candidate if
  speed matters. It would be a separate one-variable change, run after the base A/B.
- qwen3.8:27b already backs `coder` and `architect-high-slow`, so the finalist adds no disk.
- Losers: `gemma4-vision-ui-nemotron*` and `gemma4-vision-ui-e4b*`. Builds share their base's blobs, so removing them frees
  almost nothing. Prune on request; keep their Modelfiles.

## Promotion (2026-11-29)

The user promoted two roles from this screen as **judgment calls**. The evidence is n=2 per build with verdict Refine, and
a shootout alone never meets a pass signal.

- `vision-fast`: `modelfiles/vision-fast/Modelfile`, a copy of `modelfiles/gemma4-vision-ui/Modelfile` (v2 on gemma4:26b).
  Digest 9e6b48ed2f44, identical to `gemma4-vision-ui`.
- `vision-pro`: `modelfiles/vision-pro/Modelfile`, a copy of `Modelfile.qwen27b` (v2 on qwen3.8:27b). Digest 9462779ced49,
  identical to `gemma4-vision-ui-qwen27b`.

Identity was proved by diffing `ollama show --modelfile` (header dropped, lines sorted) against the shootout tag: no
differences. Neither role tag existed before, so there was nothing to roll back. The n=4 A/B of vision-pro against
vision-fast is still open, and it is what would turn this into a met signal.
