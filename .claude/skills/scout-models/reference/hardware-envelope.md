# Hardware envelope

The single reference for "will this model run well here". Every lab skill reads it.

**There are two machines. Check which one you're on first:** run `sysctl -n hw.memsize`. A result of 128 GiB means the MacBook Pro, and everything below the Mac Studio section applies. A result of 32 GiB means the Mac Studio; use the Mac Studio section.

## Mac Studio: M1 Max, 32 GB

- GPU working set: about 21 GB by default. For machines with 36 GB or less, macOS gives the GPU about 2/3 of RAM, not 75%.
- Budget: keep weights at or under ~18 GB, and keep `num_ctx` at or under 16k for 26–27B bases. qwen3.8:27b (17.7 GB) and gemma4:26b (18.7 GB) are the ceiling.
- Too big: qwen4:35b-a3b-nvfp4 (35 GB), nemotron-3.5-super, mistral-small-4, qwen3.8-flash-next, and flint:40b-a2b (22.9 GB, just over the limit).
- The M1 Max has less memory bandwidth than the M5 Max, so tok/s is lower. Results from this machine are not promotion evidence.
- Weight store: the default `~/.ollama/models`. Check free space with `df -h ~` before pulling.

## MacBook Pro 16: M5 Max, 128 GB

## Memory

- 128 GB unified memory, shared by the CPU, the GPU and macOS.
- **The GPU working-set limit is the real ceiling, not 128 GB.** macOS defaults it to roughly 75% of RAM (about 96 GB) unless `sysctl iogpu.wired_limit_mb` is set (a value of 0 means default). Read it with `sysctl -n iogpu.wired_limit_mb`. Changing it is a system setting: never do it without the user's explicit go-ahead.
- **Budget:** weights + KV cache + ~2 GB runtime overhead must fit under the working-set limit. Plan for ≤ ~90 GB of weights when context is modest. 100 GB+ models only work if the limit has been raised, and they leave little room for context.
- **Measure, don't assume.** After loading, `ollama ps` (or `/api/ps`) reports `size` and `size_vram`. `size_vram < size` means part of the model spilled to the CPU, and generation speed collapses. `/bench` records this as `% GPU`.
- **One large model resident at a time while measuring.** Ollama keeps recently used models loaded, so two 80–100 GB models evict each other or spill. Unload with `ollama stop <model>` (or `keep_alive: 0`) between large models.

## KV cache

- f16 KV bytes ≈ `ctx × attention_layers × kv_heads × (key_len + value_len) × 2`.
- It grows linearly with `num_ctx`. A 131k-context build on a 79 GB base can need tens of GB more than its weights. Size `num_ctx` for the role, not the base's maximum.
- Hybrid Mamba/attention models (e.g. `nemotron_h`) have few attention layers, so their KV is much smaller than the formula gives for all layers. Treat the formula as an upper bound.
- `fit.py` in this skill does the arithmetic from `/api/show` model info, or from flags taken from a Hugging Face `config.json` before pulling.

## Runners and quants

- Ollama picks a runner per model: **MLX** (safetensors, e.g. `flint:40b-a2b`, the `coder-*` builds) or **llama.cpp** (GGUF). `/api/ps` reports `runner`. When a tag offers both, prefer MLX on this machine and confirm with `/bench`.
- Good on Metal: NVFP4, int4/int8 MLX, Q4_K_M, Q5_K_M, Q8_0.
- **Avoid IQ2_* / IQ3_* lookup-table quants.** `nemotron-3.5-bolt:74b-a9b` (IQ2_XXS) ran at 0.9–3.3 tok/s and was dropped.
- **MoE with few active params is the sweet spot**: flint 40b-a2b ran at ~100 tok/s, nemotron-super 120b-a12b at ~35 tok/s, qwen flash-next 125b-a6b at ~27 tok/s (2026-11-01 smoke test).

## Thinking

- Reasoning bases spend ~5k thinking tokens on a 3-line answer by default. Set the think level per role (`--think low` in `run-thread.py`, or the request's `think` field) and record it with every benchmark or eval result.
- Some models only accept a boolean `think`. `run-thread.py` falls back to `false` on a 400.

## Disk

- The weight store is `ollama/models/` (set in Ollama.app's settings db, not `OLLAMA_MODELS`). About 1.6 TB was free on 2026-10-31.
- Builds share their base's weight blobs, so removing a build tag frees almost nothing while its base or a sibling build still references the same weights. `/lab-status` reports exclusive (reclaimable) bytes per tag and per role.

## Sizing guide

| Use | Target |
|---|---|
| Fast chat, rewrites (spark-fast, spark-chat) | 5–10 GB dense or small MoE, ≥80 tok/s |
| Daily agentic / coding | ~20–30 GB MoE, ≥60 tok/s (flint class) |
| Precision review, vision, "push the limits" | 60–90 GB MoE, ≥25 tok/s, context sized to fit |
