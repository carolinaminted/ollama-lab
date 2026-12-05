# Bench — gemma4-26b-default, 2026-12-04

Prompt set: `benchmarks/prompts/speed-v1.md` · Ollama 0.40.21 · think: model default · one model resident at a time

| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |
|---|---|---|---|---|---|---|---|---|---|
| gemma4:26b | llamacpp | Q4_K_M | 0.0 | 2197.0 | 132.6 | 1.8 | 100 | 65536 | 13972 |

**Corrections (measured by hand, 2026-12-04):** Mem GB is wrong. Ollama `/api/ps` reports 1.7 GB for llamacpp runners; the `llama-server` process RSS was **19.6 GB**. Load s is wrong; a manual cold load took **1.9 s**. For comparison, qwen4:35b-a3b-nvfp4 (mlx): `/api/ps` 24.4 GB vs runner RSS 22.7 GB. MLX reporting is close.
