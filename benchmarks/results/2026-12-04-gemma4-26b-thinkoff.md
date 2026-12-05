# Bench — gemma4-26b-thinkoff, 2026-12-04

Prompt set: `benchmarks/prompts/speed-v1.md` · Ollama 0.40.21 · think: false · one model resident at a time

| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |
|---|---|---|---|---|---|---|---|---|---|
| gemma4:26b | llamacpp | Q4_K_M | 0.0 | 2267.8 | 101.1 | 1.8 | 100 | 65536 | 0 |

**Corrections (2026-12-04):** Gen tok/s 101.1 is a simple mean that includes Q3, which correctly answered with only a count (3 tokens, 40 tok/s is noise). Q1/Q2 mean is **131.6**. Mem GB is wrong for llamacpp (see `2026-12-04-gemma4-26b-default.md`): real RSS ~19.6 GB. Load s 0.0 is a bench.py bug.
