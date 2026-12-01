---
name: bench
description: Use when measuring how fast a local Ollama model runs on this Mac and whether it fits in GPU memory - after pulling a new base, before choosing a base for a role, after an Ollama upgrade, or when asked "how fast is X", "does X fit", "benchmark X", "compare speed of X and Y". Records load time, prompt and generation tok/s, memory, % GPU and runner, one model at a time, on a frozen prompt set.
---

# Bench

Speed and fit, measured the same way every time, so numbers compare across models and Ollama upgrades. Quality is not measured here; that's what `/role-shootout` and the `evaluating-local-models` skill are for. Fit rules are in `../scout-models/reference/hardware-envelope.md`.

## Run

```sh
python3 .claude/skills/bench/bench.py <model> [<model> ...] --label <short-name> [--think low|false]
```

- **The machine must be quiet.** The script aborts if another model is loaded or an `ollama pull` is running. Don't reach for `--force` to get past this: if another session is running evals, wait. Use `--force` only when the user accepts contaminated numbers. The report says so in bold.
- Models run one at a time: load, run each prompt, read `/api/ps`, unload (`keep_alive: 0`). One large model resident means no eviction or CPU spill between candidates.
- **Reasoning bases:** run once with the model default and once with `--think low` (or `false` for boolean-only models). Report both, because thinking tokens dominate wall time.
- The default prompt set is `benchmarks/prompts/speed-v1.md` (frozen). A different workload means a new prompt-set file, never an edit.

## Read the result

`benchmarks/results/<date>-<label>.md` plus a `.json` sidecar with per-prompt detail.

| Column | Watch for |
|---|---|
| % GPU | < 100 means part of the model spilled to CPU. Treat as "does not fit at this context", whatever the tok/s says. |
| Gen tok/s | Compare against the role's floor in the envelope's sizing guide. |
| Long-prompt tok/s | Prompt processing on ~6k words. Matters for review and long-context roles. |
| Load s | Cold-load cost. Large on 80–100 GB models. |
| Runner | `mlx` vs `llamacpp`. If a tag offers both, bench both before choosing. |
| Thinking chars | Non-zero with think off means the setting isn't respected. |

## Record

- If the Notion **Benchmark Runs** database exists (🦙 Local AI Models; IDs in `../CLAUDE.md`), write one row per model: Model, Test Set (the prompt-set row), Ollama version, Think, Load s, Prompt tok/s (long-prompt), Gen tok/s, Contaminated, Results path. Create the Models or Test Sets row first if it's missing. Lab rows are written without asking.
- Tell the user the headline in one line per model: tok/s, GB, % GPU, verdict against the role floor.
