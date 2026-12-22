# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Local Ollama lab for finding the best local model per agent role, then building, evaluating, benchmarking and promoting it. No build system. This folder holds the build inputs and eval evidence. The Notion record (🦙 Local AI Models, IDs in the workspace `../CLAUDE.md`) holds the model list, run history and agent cards.

## Which machine am I on?

The lab runs on two Macs with very different memory. **Check before pulling, building, benchmarking or giving fit advice:**

```sh
sysctl -n hw.memsize | awk '{print $1/1073741824 " GB"}'   # 128 = MacBook Pro, 32 = Mac Studio
```

| | MacBook Pro 16 | Mac Studio |
|---|---|---|
| Chip / RAM | M5 Max, 128 GB | M1 Max, 32 GB (`Mac13,1`) |
| GPU working set (default) | ~96 GB | ~21 GB (macOS gives ≤36 GB machines about 2/3 of RAM) |
| Lab path | `~/Codebase/jhh-ai/ollama/` (weight store in `models/`) | `~/jhh-repo/ollama-lab/` (weights in the default `~/.ollama/models`) |
| Role | Primary lab. All evals, benchmarks and promotions happen here. | Runs the small and mid models only. |

**Promoted roles on the Mac Studio:**

| Role | Base | Runs on Mac Studio? |
|---|---|---|
| spark-fast | gemma4:e2b | ✅ |
| spark-chat | gemma4:e4b | ✅ |
| coder, vision-pro | qwen3.8:27b (17.7 GB) | ✅ with `num_ctx` ≤ 16k |
| architect-low-fast | gemma4:26b (18.7 GB), Studio only; the MacBook Pro build is qwen4 | ✅ with `num_ctx` ≤ 16k, built from `modelfiles/architect/Modelfile.gemma26b` |
| architect-high-fast, architect-high-slow, vision-fast | qwen4:35b-a3b-nvfp4 (35 GB; promoted 2026-12-04) | ❌ MacBook Pro only |
| reviewer | mistral-5-nano:95b-a7b-nvfp4 (54.6 GB; promoted 2026-12-21) | ❌ MacBook Pro only |

Variant-only bases: `lfm3:1.7b-mxfp8` and `mimo-v2.6:9b-nvfp4` fit. `flint:40b-a2b` (22.9 GB) is just over the working set. `frob/mistral-small-4:119b-a6b` and `qwen3.8-flash-next:125b-a6b-nvfp4` are MacBook Pro only.

Rules on the Mac Studio:

- The Modelfiles set `num_ctx 65536` for the MacBook Pro. On the Mac Studio, run `./build-studio.sh` to build `<role>-studio` tags from temporary copies with `num_ctx` lowered (32k for spark-fast and spark-chat, 16k for the 26–27B roles). Add `--check` to load each base once and report % GPU. Rerun it whenever a promoted Modelfile changes. Never commit a lowered `num_ctx` over a promoted Modelfile.
- Keep one mid-size model loaded at a time. Run `ollama stop <tag>` before loading another.
- Benchmarks and eval scores from the Mac Studio aren't comparable with MacBook Pro results. Don't record them as promotion evidence. If you record them at all, label them with the machine.

## What fits on this machine

Read `.claude/skills/scout-models/reference/hardware-envelope.md` before pulling, choosing a base or setting `num_ctx`. It covers the GPU memory limit for both machines, KV-cache sizing, runners and quants, and think levels. Check a specific model with `python3 .claude/skills/scout-models/fit.py <tag> --ctx <n>`. It reads this machine's RAM, but it assumes 75% of RAM for the GPU limit. On the Mac Studio the real limit is closer to 2/3, so leave a few GB of headroom.

## Roles and naming

- `modelfiles/<role>/Modelfile` is the promoted build, tag `<role>`.
  - Promoted roles: `spark-fast` (gemma4:e2b), `spark-chat` (gemma4:e4b), `coder` (qwen3.8:27b; a judgment-call promotion, see `evals/runs/2026-11-01-coder-round2.md`), `architect-high-slow` (qwen4:35b-a3b-nvfp4 since 2026-12-04, the same build as `architect-high-fast`; met a non-inferiority signal at n=4 in `evals/runs/2026-12-04-architect-high-slow-ab.md`, 114.38 vs qwen3.8:27b 103.62 at 0.31× the wall time; rollback tag `architect-high-slow-rollback-20261204`), `architect-high-fast` (qwen4:35b-a3b-nvfp4; met its signal at n=4 in `evals/runs/2026-12-04-architect-high-fast-ab.md`, 116.25 vs nemotron-super 101.12; rollback tag `architect-high-fast-rollback-20261204`), `architect-low-fast` (qwen4:35b-a3b-nvfp4 since 2026-12-21, the same build as the two high roles; a judgment-call promotion from the n=2 screen in `evals/runs/2026-12-04-architect-shootout.md`, 117.5 vs gemma4:26b 88.25 at 1.8× the wall time; rollback tag `architect-low-fast-rollback-20261221`), `vision-fast` (qwen4:35b-a3b-nvfp4, v5 prompt; met its signal at n=4 in `evals/runs/2026-12-04-vision-fast-ab.md`, 97.62 vs gemma4:26b 84.38; rollback tag `vision-fast-rollback-20261204`), `vision-pro` (qwen3.8:27b, same v2 prompt; about 2.5× slower), `reviewer` (mistral-5-nano:95b-a7b-nvfp4 since 2026-12-21, `num_ctx 65536`, run with `--think low`; the user's call, made before its screen on `evals/threads/reviewer.md` was scored. 1 of its 2 prompted screen runs hit `num_predict` 16384 and gave an empty answer; no rollback tag because the role is new). vision-pro met its pass signal at n=4 (`evals/runs/2026-11-29-vision-pro-ab.md`: 97.9 vs 83.0). They replace the `gemma4-vision-ui` role. Its tag was the same build as `vision-fast` and was removed on 2026-11-29. Their evals and variants still live in `modelfiles/gemma4-vision-ui/`. architect-low-fast's original gemma4:26b build and architect-high-slow's original qwen3.8 build were also judgment-call promotions from an n=2 screen; see `evals/runs/2026-11-01-architect-shootout.md`. Their shared prompt is `modelfiles/architect/SYSTEM.txt`.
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
- Every call, here and in `bench.py`, is appended to `~/.ollama-usage.jsonl` (override with `OLLAMA_USAGE_LOG`). The Lights Out Brain reads it for MLX usage, which Ollama's own log never counts. Don't delete it.
