# Bench — mistral5-nano-vs-qwen4-thinklow, 2026-12-21

Prompt set: `benchmarks/prompts/speed-v1.md` · Ollama 0.40.25 · think: low · one model resident at a time

| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |
|---|---|---|---|---|---|---|---|---|---|
| mistral-5-nano:95b-a7b-nvfp4 | mlx | mxfp4 | 0.0 | 1014.7 | 77.9 | 54.5 | 100 | 65536 | 8596 |
| qwen4:35b-a3b-nvfp4 | mlx |  | 0.0 | 2774.9 | 114.8 | 26.3 | 100 | 65536 | 591 |
