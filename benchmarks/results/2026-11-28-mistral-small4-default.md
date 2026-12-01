# Bench — mistral-small4-default, 2026-11-28

Prompt set: `benchmarks/prompts/speed-v1.md` · Ollama 0.40.19 · think: model default · one model resident at a time

| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |
|---|---|---|---|---|---|---|---|---|---|
| frob/mistral-small-4:119b-a6b | llamacpp | Q4_K_M | 0.0 | 4458.5 | 52.8 | 75.0 | 100 | 65536 | 0 |

Notes:
- Base is the community build `frob/mistral-small-4:119b-a6b` (Q4_K_M + BF16 vision projector); Ollama has no official tag.
- Its chat template accepts only reasoning_effort `none` or `high`; `think: "low"` raises a Jinja template error. Default = none (0 thinking chars). Think-high run: `2026-11-28-mistral-small4-thinkhigh.md`.
- A first paired run (mistral + nemotron in one bench.py call) failed with an uncaught HTTP 400 that did not reproduce when each model was run alone. Cause not found.
- Comparison against the architect-high-fast base: `2026-11-28-super-default.md`, `2026-11-28-super-thinklow.md`.
