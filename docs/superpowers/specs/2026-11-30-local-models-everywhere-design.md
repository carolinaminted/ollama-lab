# Local models everywhere: catalog, app wiring and a tool command

Design for the first two pieces of Ollama Lab v2. Status: awaiting approval. Written 2026-11-30 on the Mac Studio.

It builds on the review in [v2-design.md](../../v2-design.md) and replaces that document's "one local command" and "small versioned catalog" sections. The lab-repair and new-evidence work are separate pieces with their own designs (see Later pieces).

## Intent

The operator wants three jobs done by local models on either Mac: code review, screenshot reading, and fast chat for message formatting, finding information in supplied text, and step-by-step help.

They reach local models three ways, and all three must work:

1. **Pick a local model in an app.** ChatGPT desktop and Codex run on a local model through `ollama launch`.
2. **A coding agent calls a local model as a tool.** Claude Code, Codex and the VS Code extensions hand one job to a local model and take the answer back.
3. **Fallback when cloud usage runs out.** The same agents switch to running on a local model, then switch back.

Today way 1 is set up by hand and is wrong in ways nobody can see, way 2 has no defined interface, and way 3 is a command the operator has to remember with a model name that differs per Mac.

## What is true today

Checked on the Mac Studio (32 GB, Ollama 0.40.19, system Python 3.9.6):

- **Apps are told the wrong context size.** `~/.codex/ollama-launch-models.json` gives every local tag `context_window: 128000`. `~/.codex/config.toml` also sets `model_context_window = 500000` and `model_auto_compact_token_limit = 450000`, left over from a cloud model. The Studio tags are built at 32,768 (`spark-fast-studio`, `spark-chat-studio`) and 16,384 (the 26–27B tags). `ollama ps` showed `spark-fast-studio` loaded at 32,768 while Codex was using it.
- **Ollama writes those files.** `ollama launch chatgpt` and `ollama launch codex` generate the model list and edit `config.toml`. `~/.ollama/launch/codex-app-restore.json` holds what `--restore` puts back. Anything the lab writes there can be overwritten by the next launch.
- **A request's system message replaces the Modelfile prompt.** Confirmed with a render-only request to `/api/chat` on `spark-fast-studio`: with no system message the rendered prompt starts with the Modelfile's "You are Spark…"; with one, the Modelfile text is absent. Apps send their own instructions, so inside an app a role tag is its base weights plus its `PARAMETER` lines. This was not tested through the `/api/codex/v1` endpoint itself.
- **The app list does not match the jobs.** `~/.ollama/config.json` offers `spark-chat-studio`, `spark-fast-studio`, `architect-low-fast-studio`, `architect-high-slow-studio` and `vision-pro-studio`. `coder-studio` and `vision-fast-studio` are installed but not offered.
- **Context limits live in three places:** the promoted Modelfiles (MacBook Pro values), the `ROLES` array in [build-studio.sh](../../../build-studio.sh), and the tables in CLAUDE.md.
- **Machine checks fail on the Studio.** The session hook runs [lab_status.py](../../../.claude/skills/lab-status/lab_status.py), which needs Python 3.12 syntax and assumes weights at `<repo>/models`. The Studio has Python 3.9.6 and the default store `~/.ollama/models`. `build-studio.sh --check` prints nothing and exits 0 when the model is missing from the running-model list.
- **Ollama already has the fallback.** `ollama launch claude|codex|chatgpt|vscode --model <tag>` and `--restore` exist.
- **`~/.local/bin` is on PATH.**

## Goals

- One checked-in catalog says, per machine, which tag does which job, at what tested context, with what evidence.
- The apps are told the true context of every local model they offer, on both Macs, and stay correct after `ollama launch` rewrites its files.
- Any agent with a shell can run one command to get a code review, a screenshot reading or a quick answer from the right local model for this Mac, with the lab's tuned prompt applied.
- Switching an agent to a local model and back is one command each way, with no model name to remember.
- The session hook and status checks work on the Studio's Python 3.9.6.
- Every decision in the catalog is testable offline.

## Non-goals

- An MCP server. The command is the tool. A wrapper can come later.
- New evals, fresh screenshots, a code-review thread or a tool-calling check. Those are the new-evidence piece.
- Fixes to the benchmark, scoring, sandbox and eval runner. Those are the lab-repair piece.
- Detecting that cloud usage has run out. The operator runs the fallback command.
- Changing any promoted Modelfile, prompt or the `-studio` tag naming.
- New builds, with one exception: an app-only tag at a larger context when no existing tag can drive an app on a machine (see App wiring).
- New work on the three architect roles. They stay built and stay in the catalog as entries, with no job assigned.
- Syncing the catalog to Notion. Notion keeps the run history. The catalog becomes the record of what runs where.
- Retrieval or web search for "finding information". The quick-answer job works on text the caller supplies.

## Anti-goals

These would make the work a failure even if it runs:

- A local model answers from a silently truncated input.
- The catalog becomes a third hand-kept list next to the two Ollama already writes.
- The operator's Codex or Claude Code settings are left in a state `--restore` cannot undo.
- A Studio measurement is recorded as promotion evidence.
- The tool command prints a confident answer when the model was missing, the wrong build, or partly on CPU, without saying so.

## Constraints

- Python standard library only, compatible with Python 3.9.
- Two Macs with different repo paths (`~/Codebase/jhh-ai/ollama/` and `~/jhh-repo/ollama-lab/`) and different weight stores. Nothing may hard-code either.
- Mac Studio GPU working set is about 21 GB. One 26–27B model (16–18 GB) plus a spark model (7.5–9.5 GB) do not fit together.
- The repo has a GitHub remote. No personal paths, account identifiers or private screenshots go in checked-in files.
- Existing scripts and skills keep working as entry points.

## Approaches

1. **One catalog, generated settings, a command as the tool. Chosen.** A checked-in catalog is the only model list. A sync step corrects what the apps are told. Agents call one command for the three jobs. It is plain Python with no server, works from any agent that has a shell, and is easy to test offline.
2. **Same catalog, with an MCP server as the tool.** Tools appear typed in every client. It costs a long-running process, registration in four clients, and a dependency or a hand-written protocol layer, and it is harder to test. It can be added on top of approach 1 without changing it.
3. **Instructions only.** Fix the app list by hand and tell agents to run `ollama run <tag>`. It is the cheapest, and it is how the current list came to be wrong. It also cannot apply a size check before sending input.

The operator handed over the how and approved approach 1 on 2026-11-30.

## Design

### The catalog

One JSON file, `catalog.json`, at the repo root. It holds:

- **Machines.** Each has an id, how to recognise it (RAM in GiB), and its GPU budget in GB. Two entries: `macbook-pro` (128) and `mac-studio` (32).
- **Roles.** Each has its Modelfile path, base tag, and promotion evidence link. Per machine it has the local tag, the tested context, whether it runs there at all, the expected build digest and the base weights digest.
- **Jobs.** Each maps to a role: `review` → `coder`, `screenshot` with mode `fast` → `vision-fast` and mode `pro` → `vision-pro`, `quick` → `spark-fast`. Each job also records its think setting: off for `coder` and the spark roles, model default for the vision roles, matching the promotion evidence.
- **App offers.** Per machine, which roles are offered to apps and which one is the fallback default.

The MacBook Pro context for each role comes from its promoted Modelfile. For `coder` that is 32,768, not the 65,536 CLAUDE.md states.

Rules:

- A value nobody has measured is the string `unknown`, never a guess. MacBook Pro digests start as `unknown` and are recorded on that machine.
- The catalog is the only place a per-machine context limit is written. The Studio builder reads its contexts from the catalog. The tables in CLAUDE.md and AGENTS.md point at it.
- A schema check runs in the tests and at the start of every command.

### The `lab` command

A small Python package in the repo with one entry script, linked into `~/.local/bin/lab` by an install step. It finds the repo through the link, so it works from any directory on either Mac.

| Command | What it does |
|---|---|
| `lab ask review` | Reviews a diff or file from stdin or `--file`. |
| `lab ask screenshot --image PATH [--mode fast\|pro] [QUESTION]` | Reads a screenshot. Default mode is `fast`. |
| `lab ask quick [TEXT]` | Quick answer or rewrite. Takes text as an argument, stdin, or both. |
| `lab explain [JOB]` | Prints which tag this Mac would use, its context, digest status and evidence link. Loads nothing. |
| `lab doctor` | Checks this Mac against the catalog and the apps against the truth. Read-only. |
| `lab sync` | Corrects what the apps are told. Shows the change and backs up first. |
| `lab build [ROLE ...]` | Builds this machine's tags from the promoted Modelfiles at the catalog's contexts. |
| `lab fallback APP [--restore]` | Switches Claude Code or Codex to this Mac's fallback model, or back. |
| `lab install` | Links the command and adds the agent instructions. |

`lab ask` behaviour:

- It sends the job to the role tag through `/api/chat` with **no system message**, so the Modelfile's tuned prompt applies.
- The answer goes to stdout and nothing else does. One line on stderr gives the tag, context, GPU share and elapsed time. Thinking text is never printed.
- **Before sending**, it estimates the input size. If the input cannot fit the tag's context with room for the answer, it refuses and says how far over it is.
- **After the reply**, it compares the reported prompt tokens with the context. If the input was cut, it exits non-zero and says so.
- It exits non-zero with a plain reason when Ollama is down, the tag is missing, the build digest differs from the catalog, or the role does not run on this Mac. A digest of `unknown` is a warning on stderr, not a failure.
- If the model did not load fully on the GPU, it says so on stderr.

### App wiring

`lab doctor` reports, for each app Ollama has configured: the model list it was given, the context it was told for each, the true context from Ollama, and whether the catalog's offered roles are present.

`lab sync` changes only these things, and only for local tags:

- The context window fields in the model list Ollama generated.
- The two context overrides in `config.toml` while a local model is selected.
- The set of offered tags, to match the catalog.

It backs up each file before the first edit, prints a diff, and writes nothing without `--yes`. It never touches cloud model entries or credentials.

Because `ollama launch` rewrites these files, `lab fallback` and `lab sync` are the supported way in: they call `ollama launch` and then correct the result. `lab doctor` catches a launch made outside the lab.

**Which apps are covered.** `lab doctor` and `lab sync` cover every app Ollama has configured on the machine, which today is ChatGPT desktop (it shares Codex's settings files). `lab fallback` covers Claude Code and Codex. VS Code is covered through the Claude Code and Codex extensions. `ollama launch vscode` (Copilot) is out of scope.

**Which models an app may drive.** A model is offered to an app on a machine only if the app's own instructions and tool definitions leave at least half the context free. The builder measures each app's fixed overhead once per app and records it. This may mean the 26–27B models are tool-only on the Studio.

**If nothing qualifies.** When no existing tag can drive an app on a machine, the lab builds one app-only tag for it: a spark base (`gemma4:e4b` first, `gemma4:e2b` if that does not fit) at the largest context that loads fully on the GPU and meets the half-free rule. It has parameters only and no system prompt, since apps replace the prompt anyway. It is named `app-<base alias>` with the usual `-studio` suffix on the Studio, is listed in the catalog as app-only with no job and no promotion evidence, and is built by `lab build`. If even that cannot meet the rule, `lab fallback` says so and stops. The operator chose this over leaving the Studio without a fallback.

**What the picker shows.** Inside an app the role name is only a label, because the app's instructions replace the role prompt. The catalog offers one tag per distinct base model:

| Base | Offered tag | No longer offered |
|---|---|---|
| gemma4:e2b | `spark-fast` | none |
| gemma4:e4b | `spark-chat` | none |
| qwen3.8:27b | `coder` | `architect-high-slow`, `vision-pro` |
| gemma4:26b | `vision-fast` | `architect-low-fast` |

A tag that fails the half-free rule on a machine is left out of that machine's picker. Tags no longer offered stay installed and keep working as tools. `nemotron-3.5-super` is not offered to apps.

**Fallback default.** `coder` on the MacBook Pro. On the Studio, the largest offered tag that meets the half-free rule, or the app-only tag.

### Agent instructions

`lab install` adds a short marked block to the operator's global Claude Code and Codex instruction files. It tells the agent that `lab ask` exists, the three jobs, and to run `lab explain` when unsure. It shows the block and asks before writing, and it can remove the block again.

### Machine checks

- The session hook and `lab_status.py` run on Python 3.9.
- The weight store is resolved from `OLLAMA_MODELS`, then the default, then the repo's `models/`. If it cannot be verified, disk figures are reported as unknown.
- The Studio fit check distinguishes three results: fits, spills, and could not measure.

### Testing

Offline tests with the standard library's `unittest`, run from the repo root. They use saved Ollama responses and temporary copies of app files. They cover catalog validation, machine recognition, job resolution on both machines, the size refusal, the truncation check, digest mismatch, missing model, and that `lab sync` leaves cloud entries byte-identical.

A separate live smoke check runs on each Mac: `lab doctor`, `lab explain` for each job, and one `lab ask` per job.

### Where the work happens

The Studio is the first finish line. Every MacBook Pro value in the catalog stays `unknown` until the plan's last phase, which is run in a session on that Mac: record digests, measure app overhead, sync its apps, and run the smoke check.

## Acceptance

- On the Studio, `lab doctor` reports today's mismatches, and reports none after `lab sync`.
- `lab ask review` on a small diff, `lab ask screenshot` on a fixture image and `lab ask quick` each return an answer on stdout from the catalog's tag for this Mac.
- An input larger than the context is refused before any model loads.
- `lab explain` names the same tag on the Studio that `lab ask` uses, and the MacBook Pro tag when the tests select that machine.
- `lab fallback codex` followed by `lab fallback codex --restore` leaves `config.toml` identical to where it started. This holds on the Studio too, using an app-only tag if no existing tag qualifies.
- A new session on the Studio starts with the hook's status line and no Python error.
- The same checkout passes the offline tests on both Macs.

## Left to the builder

- File layout inside the package and the catalog's exact field names.
- How input size is estimated before sending. It must err toward refusing.
- How `lab sync` edits `config.toml` without a TOML writer in the 3.9 standard library, as long as untouched lines stay byte-identical.
- Whether `lab sync` corrects the files after `ollama launch --config` or after a normal launch.
- How Claude Code learns the local model's context under `ollama launch claude`.
- What Ollama does when a tool call needs a 26–27B model while a spark model is loaded on the Studio. The required outcome is fixed: the caller is told if the answer came from a model partly on CPU, and no model is unloaded without it being reported.
- Whether `build-studio.sh` becomes a thin wrapper over `lab build` or reads the catalog itself.

## Calls made by the designer

The operator approved the picker, the app-only tag and `coder` as the MacBook Pro fallback default on 2026-11-30. The calls below were not decided by the operator and are open to correction:

- The command is named `lab` and installed by a link in `~/.local/bin`.
- `quick` uses `spark-fast`; `review` uses `coder`; `screenshot` defaults to `fast`.
- The "half the context free" rule for letting a model drive an app.
- `lab fallback` covers Claude Code and Codex only; Copilot in VS Code is out.
- The MacBook Pro work is the plan's last phase, run on that Mac.
- The app-only tag's name and that it carries no system prompt.
- `lab sync` and `lab install` show a diff and need `--yes`.
- An `unknown` digest warns and a different digest fails.
- The catalog replaces Notion as the record of what runs where. Notion is not updated by this work.
- Python 3.9 compatibility over requiring a newer Python on the Studio.

## Later pieces

- **Lab repair.** Long-prompt speed selected by ID with dated corrections, separate planned, completed and scored counts, a sandbox for generated code, native tags and recorded settings in the eval runner, and the label mapping written before generation.
- **New evidence, on the MacBook Pro.** A code-review eval with known defects, a fresh screenshot set split into a tuning set and a sealed set, and a tool-calling check for a local model driving an app.
