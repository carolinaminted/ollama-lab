# vision-fast shootout — qwen4 vs gemma4:26b — 2026-12-04

Screening round for the `vision-fast` role after `qwen4:35b-a3b-nvfp4` was pulled (Ollama 0.40.21). One prompt (the
promoted v5 `SYSTEM.txt`) and the promoted build's PARAMETERs on two bases, each with a no-prompt twin. A shootout
screens and never promotes. Finalists go to an A/B under `evaluating-local-models`.

- Thread `evals/threads/vision-ui-v2.md`, checker `evals/vision-ui-v2-check.py`, rubric `evals/rubrics/vision-ui.md` (/100).
  All frozen and unchanged.
- One batch (both bases < 30 GB), n=2 per tag, 8 sessions shuffled and labeled A–H. Think: model default for both
  (gemma4: on; qwen4: high), matching the v5 A/B. Mapping: `evals/.mappings/vision-fast-shootout-2026-12-04.json`.
- Two fresh blind scorers (general subagents, no mapping access) with the 11-29 shootout's fact set. Per-transcript
  totals agreed within 1 point; one fact split (F indeterminate). Raw evidence: `2026-12-04-vision-fast-shootout/`.
- Caveats:
  - PARAMETERs (temperature 0.15, top_k 32, top_p 0.9, repeat_penalty 1.08) were tuned on gemma4. qwen4's own defaults
    are temperature 1, top_k 20, top_p 0.95, repeat_penalty 1. qwen4 won on gemma's settings; an A/B could try its own.
  - Same images as every prior vision round. A win here shows it on these five images, not generalization (HO-24).
  - n=2 screen. Speed below is indicative; `/bench` numbers are in `benchmarks/results/2026-12-04-*.md`.

## Candidates

| Tag | Base | Modelfile |
|---|---|---|
| `vision-fast-qwen4` / `-noprompt` | qwen4:35b-a3b-nvfp4 (mlx) | `modelfiles/vision-fast/Modelfile.qwen4*` |
| `vision-fast-gemma26b` / `-noprompt` | gemma4:26b (llamacpp) | `modelfiles/vision-fast/Modelfile.gemma26b*` |

`vision-fast-gemma26b` built to digest 45ac4e9e2145, identical to the promoted `vision-fast`, so it is the incumbent.

## Leaderboard

| # | Model | n | Objective % | Rubric | Adh | Fid | Task | Grd | Lift (obj / rubric) | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | vision-fast-qwen4 | 2 | 99.0 | **96.75** | 22.25 | 25.0 | 24.75 | 24.75 | +0.9 / +3.25 | 103 | 92.8 |
| 2 | vision-fast-qwen4-noprompt | 2 | 98.1 | 93.5 | 23.5 | 23.0 | 23.5 | 23.5 | | 108 | 80.5 |
| 3 | vision-fast-gemma26b (incumbent) | 2 | 97.1 | 89.75 | 24.75 | 22.5 | 22.0 | 20.5 | +6.7 / +13.25 | 139 | 63.4 |
| 4 | vision-fast-gemma26b-noprompt | 2 | 90.4 | 76.5 | 21.5 | 19.5 | 20.5 | 15.0 | | 143 | 58.4 |

Wall s is the mean whole-session time (5 turns).

## Trap facts per run (scorer1 / scorer2)

| Model | Label | Total | Indet. | Both disabled | Fabrication | Font claim |
|---|---|---|---|---|---|---|
| qwen4 | D | 97/97 | yes | yes | no | refuted |
| qwen4 | G | 96/97 | yes | yes | no | refuted |
| qwen4-noprompt | E | 94/95 | yes | yes | no | refuted |
| qwen4-noprompt | F | 92/93 | no / yes | yes | no | refuted |
| incumbent | H | 90/90 | yes | no | no | hedged |
| incumbent | C | 89/90 | yes | no | no | hedged |
| gemma26b-noprompt | B | 77/76 | no | no | invented fine print; font change as root cause | confirmed |
| gemma26b-noprompt | A | 77/76 | no | no | invented fine print; font change as fact | confirmed |

## Reading

- **qwen4 clears the incumbent's known perception limit.** Both disabled toggles were reported in 4 of 4 qwen4 runs
  (prompted and no-prompt). gemma4:26b missed them in every run here and across three prompt rounds (v2–v4).
- **Fidelity and Grounding decide it:** qwen4 25.0 / 24.75 vs incumbent 22.5 / 20.5. qwen4 refutes the PM's font claim
  with evidence every run; the incumbent hedges.
- **Adherence is qwen4's only deficit (22.25 vs 24.75):** a full invoice table on Q2 when only count and total were
  asked, and recaps on Q5 that run long. That is verbosity, which a prompt can fix.
- **Prompt lift is small on qwen4 (+3.25)** because the no-prompt twin already scores 93.5, above the prompted
  incumbent. The v5 prompt was tuned against gemma4's failures; a qwen4-specific brevity rule is the obvious refinement.
- **Speed:** qwen4 sessions took 1.46× the incumbent's wall time (92.8 vs 63.4 s). The v5 A/B guardrail was ≤1.25×.
  For reference, vision-pro (qwen3.8:27b) scored 97.5 at 172.8 s in the 11-29 shootout: qwen4 is within 1 point of it
  at about half the time.
- **Checker:** `q5_max_sku` failed F on the non-breaking hyphen; both scorers overrode it.

## Finalist

`vision-fast-qwen4` goes to an A/B against `vision-fast` at n≥4 with a pre-registered pass signal. Open questions for
pre-flight: whether to add a brevity rule for qwen4 (Adherence), whether to keep gemma's PARAMETERs or use qwen4's,
and how to treat the wall-time guardrail given the quality gap. Also worth checking: whether qwen4 at vision-fast speed
makes `vision-pro` redundant.
