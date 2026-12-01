# Bench — qwenflash-gpu-fit, 2026-11-01 (failed, contaminated)

Model: `qwen3.8-flash-next:125b-a6b-nvfp4` (MLX runner, 105.1 GB resident per `ollama ps`) · prompt set `benchmarks/prompts/speed-v1.md` · think low · Ollama 0.40.13 · `iogpu.wired_limit_mb` unset (default ~103 GB)

**Result: no numbers.** The model loaded at 20:12:47. Q1 failed after 1m10s with HTTP 500. Server log, 20:14:49:

```
runtime OOM detected; expiring loaded models ... mlx runner failed: panic: mlx: [METAL] Command buffer
execution failed: Insufficient Memory (kIOGPUCommandBufferCallbackErrorOutOfMemory)
```

**Contaminated:** the machine was quiet at start. Another session then loaded `spark-chat` (~9.6 GB) while flash-next was resident, putting ~115 GB on a ~103 GB limit. That session's own `/api/chat` also got a 500 at 20:15:00. The run doesn't show whether flash-next fits alone.

**Still open:** re-run alone with nothing else in use, e.g. `/bench qwen3.8-flash-next:125b-a6b-nvfp4 --think low`. Even alone it's 105 GB against ~103 GB plus KV cache, so an OOM or partial GPU offload is likely without raising `iogpu.wired_limit_mb`. Raising it is a system setting and the user's call.
