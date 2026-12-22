# Bench — mistral5-nano-vs-qwen4-default, 2026-12-21

Prompt set: `benchmarks/prompts/speed-v1.md` · Ollama 0.40.25 · think: model default · one model resident at a time

| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |
|---|---|---|---|---|---|---|---|---|---|
| mistral-5-nano:95b-a7b-nvfp4 | mlx | mxfp4 | 0.0 | 1267.9 | 86.1 | 54.6 | 100 | 65536 | 15528 |
| qwen4:35b-a3b-nvfp4 | mlx |  | 0.0 | 2483.3 | 74.6 | 26.3 | 100 | 65536 | 4135 |
