# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Local Ollama lab for finding the best local model per agent role on this Mac (M5 Max, 128 GB), then building, evaluating, benchmarking and promoting it. Not a git repo, no build system. This folder holds the build inputs and eval evidence. The Notion record (🦙 Local AI Models, IDs in the workspace `../CLAUDE.md`) holds the model list, run history and agent cards.

## What fits on this machine

Read `.claude/skills/scout-models/reference/hardware-envelope.md` before pulling, choosing a base or setting `num_ctx`. It covers the GPU memory limit (~103 GB by default), KV-cache sizing, runners and quants, and think levels. Check a specific model with `python3 .claude/skills/scout-models/fit.py <tag> --ctx <n>`.

## Roles and naming

- `modelfiles/<role>/Modelfile` is the promoted build, tag `<role>`.
  - Promoted roles: `spark-fast` (gemma4:e2b), `spark-chat` (gemma4:e4b), `coder` (qwen3.8:27b; a judgment-call promotion, see `evals/runs/2026-11-01-coder-round2.md`), `architect-high-slow` (qwen3.8:27b), `architect-high-fast` (qwen4:35b-a3b-nvfp4; met its signal at n=4 in `evals/runs/2026-12-04-architect-high-fast-ab.md`, 116.25 vs nemotron-super 101.12; rollback tag `architect-high-fast-rollback-20261204`), `architect-low-fast` (gemma4:26b), `vision-fast` (qwen4:35b-a3b-nvfp4, v5 prompt; met its signal at n=4 in `evals/runs/2026-12-04-vision-fast-ab.md`, 97.62 vs gemma4:26b 84.38; rollback tag `vision-fast-rollback-20261204`), `vision-pro` (qwen3.8:27b, same v2 prompt; about 2.5× slower). vision-pro met its pass signal at n=4 (`evals/runs/2026-11-29-vision-pro-ab.md`: 97.9 vs 83.0). They replace the `gemma4-vision-ui` role. Its tag was the same build as `vision-fast` and was removed on 2026-11-29. Their evals and variants still live in `modelfiles/gemma4-vision-ui/`. architect-high-slow and architect-low-fast were judgment-call promotions from an n=2 screen; see `evals/runs/2026-11-01-architect-shootout.md`. Their shared prompt is `modelfiles/architect/SYSTEM.txt`.
  - `spark-reasoning` and `architect-scout` tags were removed 2026-11-01; their Modelfiles remain.
- `Modelfile.<alias>` builds as `<role>-<alias>`. A shootout builds each base twice: `<role>-<alias>` and `<role>-<alias>-noprompt`. The no-prompt twin measures prompt lift.
- A role with a shared prompt keeps it in `modelfiles/<role>/SYSTEM.txt` (pattern: `coder/`).
- `Modelfile.BUILT-<score>` is a frozen snapshot from `ollama show --modelfile`. Its `FROM` points at a raw blob path, so replace `FROM` before rebuilding from it.
- The old `gemma4-ui-auditor*` tags were removed on 2026-11-29, unscored. Their Modelfiles stay in `modelfiles/gemma4-vision-ui/`.

## The loop

1. `/scout-models <role>`: find candidates that fit, before pulling anything.
2. `/bench <tags>`: speed, memory and % GPU on a quiet machine.
3. `/role-shootout <role>`: one prompt across many bases plus no-prompt twins. It screens and never promotes.
4. A/B the top 1–2 with the `evaluating-local-models` skill: pre-registered pass signal, n≥4.
5. `/promote`: rollback tag, snapshot, rebuild, prove identical, record.

Use `/lab-status` for what's loaded, stale or prunable, and the disk a removal really frees.

## Layout and rules

- `models/` is the Ollama weight store (`OLLAMA_MODELS`, ~260 GB of blobs). Ollama manages it, so never edit, move or `find`/`du` into `blobs/` casually. Builds share their base's blobs, so `ollama rm` of a build frees almost nothing.
- `evals/threads/*.md` hold frozen multi-turn threads. **Never edit a thread once a run has scored against it.** A new version goes in a new file. An objective checker (`evals/<role>-check.py`, pattern `coder-check.py`) is frozen with its thread and runs model code untrusted.
- `evals/runs/YYYY-MM-DD-<role>-<round|score>.md` holds one file per scored run.
- `evals/rubrics/` is only for rubrics that diverge from the `evaluating-local-models` skill's default.
- `benchmarks/prompts/` holds frozen speed prompt sets (`speed-v1.md`). `benchmarks/results/` holds tok/s and memory tables per model and date. Record contamination caveats (concurrent pulls, other loaded models, cold loads) inline.

## Commands

```sh
ollama create <role> -f modelfiles/<role>/Modelfile               # build promoted
ollama create <role>-<alias> -f modelfiles/<role>/Modelfile.<alias>
ollama show --modelfile <tag>                                     # what's actually built

# Blind multi-model eval: each model:runs pair becomes one continuous /api/chat session
python3 evals/run-thread.py evals/threads/<thread>.md <outdir> <mapping.json> modelA:2 modelB:2 [--think low]
```

`run-thread.py` notes:

- It talks to `localhost:11434`, so the Ollama server must be running.
- It parses only `## Qn ...` headings each followed by a bare ```` ``` ```` fence. Fences with a language tag are skipped.
- It sends fence contents verbatim. The `"""` wrappers in `spark.md`/`spark-reasoning.md` are meant for interactive `ollama run` and get sent literally through the API.
- Transcripts are shuffled and labeled A, B, C… with no model names inside. Keep `mapping.json` outside anything the scorer reads, so not in `<outdir>`.
