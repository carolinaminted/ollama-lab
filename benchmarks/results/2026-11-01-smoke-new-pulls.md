# Smoke test — new pulls, 2026-11-01

Prompt: review a 132-line `services/scoringService.ts` merge diff (commit f053e3f), list up to 3
correctness concerns. Run with `ollama run --verbose`, default settings, thinking on.
**Caveat:** a 105 GB pull was writing to disk during every run; load times and bolt's speed are
contaminated. Re-run before trusting the numbers.

| Model | Load | Prompt tok/s | Gen tok/s | Thinking tokens | Verdict quality |
|---|---|---|---|---|---|
| flint:40b-a2b | <1 s (warm) | 50 | 101 | ~5100 | Caught the dropped Admin filter, zero-default, displayName override. Good. |
| nemotron-3.5-super:120b-a12b | 20 s (warm); 10 min cold during pull | 165 | 35 | ~5600 | Caught undefined rank, zero-default, dropped alpha tie-break. Best reasoning. |
| nemotron-3.5-bolt:74b-a9b | 16 s | 18 | 10 | — | One-word test only. Speed implausibly low; retest. |

Notes
- Both reasoning models spend ~5k tokens thinking for a 3-line answer. Use `--think=low` or
  `--hidethinking`; set in Modelfile when building agents.
- flint's final answer is ~3x faster than super with comparable findings. Daily driver candidate.
- super's findings were more precise (undefined rank, tie-break). code-reviewer base candidate.

## Quiet-disk re-run (pull finished)

| Model | Load | Prompt tok/s | Gen tok/s | Findings |
|---|---|---|---|---|
| nemotron-3.5-bolt:74b-a9b (alone, think off) | 6 s | 7 | **3.3** | Review run: 0.9 tok/s, 7.5 min. Findings were fine (admin filter, rank trust, dropped fallback) but unusable at this speed. |
| qwen3.8-flash-next:125b-a6b-nvfp4 | 17 s | 100 | 27 | ~1100 thinking tokens (leanest). Caught undefined rank; **hallucinated** that `{...null}` throws a TypeError (it does not). |

Bolt 74b verdict: `ollama show` reports `IQ2_XXS` quantization, `nemotron_h_moe` (hybrid Mamba MoE)
on the llama.cpp runner, with a failed `dflash` draft-model init in the log. The IQ2 lookup-table
quant is slow on Metal and the only other 74b tag (`74b-a9b-iq2`) is the same quant. Not a contention
artifact. **Do not build on bolt 74b.** For vision-UI work use `nemotron-3.5-super:120b-a12b` (35 tok/s,
vision) or `nemotron-3.5-bolt:e4b` (7 GB) if a small one is wanted.

Ranking for league work after both runs:
1. flint:40b-a2b — 101 tok/s, good findings. Agentic edits / daily driver.
2. nemotron-3.5-super:120b-a12b — 35 tok/s, most precise. code-reviewer base candidate.
3. qwen3.8-flash-next — 27 tok/s, one hallucination. Keep as a curiosity; not a base yet.
4. nemotron-3.5-bolt:74b — 3 tok/s. Candidate for removal (24 GB).
