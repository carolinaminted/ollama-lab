# ollama/

Local Ollama assets for this workspace. Not version controlled.

| Folder | Holds |
|---|---|
| `models/` | Weight store (`OLLAMA_MODELS`). Managed by Ollama; never edit by hand. |
| `modelfiles/<agent>/` | One folder per built agent. `Modelfile` is the current build; `Modelfile.<variant>` are alternates. `Modelfile.BUILT-<score>` is a frozen snapshot recovered with `ollama show --modelfile`. |
| `evals/threads/` | Frozen multi-turn eval threads. Never edit once a run has scored against them. `spark-chat.md` = dev-setup/coding-adjacent chat (reserved for comparing coding models). `spark-casual.md` = non-technical conversational chat. |
| `evals/runs/` | One file per scored run: `YYYY-MM-DD-<agent>-<score>.md`. |
| `evals/run-thread.py` | Runs a thread against N models via the Ollama API, blind-labels transcripts, records tok/s. `--think low` for thinking models. See its docstring. |
| `evals/coder-check.py` | Objective checks for `threads/coder.md`: runs the hidden `parse_duration` cases and the `render` fixture on a transcript's Q1/Q5 code. |
| `evals/rubrics/` | Rubrics that diverge from the `evaluating-local-models` skill default. |
| `benchmarks/prompts/` | Frozen prompt sets for speed/memory runs (`speed-v1.md`, used by `/bench`). |
| `benchmarks/results/` | tok/s and memory tables per model and date. |
| `.claude/skills/` | Lab skills: `/scout-models`, `/bench`, `/role-shootout`, `/lab-status`, `/promote`. `scout-models/reference/hardware-envelope.md` is the fit rulebook for this Mac. |

Build: `ollama create <agent> -f modelfiles/<agent>/Modelfile`
Model list and fit notes: Notion 🦙 Local AI Models (IDs in `../CLAUDE.md` once created).
