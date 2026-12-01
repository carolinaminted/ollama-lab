# Bench — spark-challengers, 2026-11-28

Prompt set: `benchmarks/prompts/speed-v1.md` · Ollama 0.40.19 · think: false · one model resident at a time

| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |
|---|---|---|---|---|---|---|---|---|---|
| mimo-v2.6:9b-nvfp4 | mlx | nvfp4 | 0.0 | 2354.6 | 64.2 | 10.7 | 100 | 65536 | 0 |
| gemma4:e4b | llamacpp | Q4_K_M | 0.0 | 3724.5 | 113.7 | 1.8 | 100 | 65536 | 0 |
| lfm3:1.7b-mxfp8 | mlx | mxfp8 | 0.0 | 9265.9 | 152.6 | 3.0 | 100 | 65536 | 0 |
| gemma4:e2b | llamacpp | Q4_K_M | 0.0 | 9812.0 | 177.1 | 1.3 | 100 | 65536 | 0 |
