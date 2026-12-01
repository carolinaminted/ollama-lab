# Ollama Lab

This repo holds Ollama Modelfiles, evaluation scripts, benchmark prompts, and run evidence. The lab scripts use Bash and Python 3. Use Python 3.12 or newer for `lab_status.py`. Live runs need Ollama at `localhost:11434`. There is no project-wide build or test command.

## Check the machine first

Before pulling, building, running evals or benchmarks, or giving model-fit advice, check which Mac you are on:

```sh
sysctl -n hw.memsize | awk '{print $1/1073741824 " GiB"}'
python3 .claude/skills/lab-status/lab_status.py --machine
```

- **128 GiB MacBook Pro:** Run the main evals, benchmarks, and promotions here. Read the [hardware guide](.claude/skills/scout-models/reference/hardware-envelope.md) before choosing a model or changing its context. For an installed model, run `python3 .claude/skills/scout-models/fit.py <tag> --ctx <tokens>`.
- **32 GiB Mac Studio:** Use `./build-studio.sh [role ...]` to build `<role>-studio` tags. It lowers context in temporary copies. Keep the promoted Modelfiles at their lab settings. Add `--check` to load the builds and report GPU fit. Keep one mid-size model loaded at a time. Label Studio measurements with the machine and keep promotion evidence on the MacBook Pro.
- Ollama manages its weight store (`OLLAMA_MODELS`). Keep weights out of Git and use Ollama commands to manage tags. Builds share weight files. Use the [prune preview](.claude/skills/lab-status/SKILL.md) to estimate actual disk savings, and confirm before removing tags.

## Build and evaluate

- `modelfiles/<role>/Modelfile` builds the promoted `<role>` tag. `Modelfile.<alias>` builds `<role>-<alias>`. Use `ollama create <tag> -f <path>` to build and `ollama show --modelfile <tag>` to inspect the installed build. Preserve `Modelfile.BUILT-*` snapshots. If reusing one, replace its machine-local `FROM` blob path in a copy.
- Follow the lab runbooks in order for model selection. [Scout](.claude/skills/scout-models/SKILL.md) for fit, [benchmark](.claude/skills/bench/SKILL.md) on a quiet machine, then use a [shootout](.claude/skills/role-shootout/SKILL.md) to screen candidates. Compare each prompted build with its no-prompt twin. Keep context and think settings consistent when comparing candidates.
- For a promotion, run a focused A/B with a pass criterion set in advance and at least four runs per build. Follow the [promotion runbook](.claude/skills/promote/SKILL.md) to keep a rollback tag and snapshot, verify the installed build matches the winner, and record the decision. A user-approved exception is a judgment call. Record the evidence and which criterion fell short.
- Keep scored threads, their checkers and image fixtures, and benchmark prompt sets frozen. Create a new version when changing what a run measures. Save eval evidence in `evals/runs/` and speed reports in `benchmarks/results/`. Record settings and any interference, such as other loaded models or active pulls.

Run a frozen thread from the repo root with a fresh transcript directory:

```sh
python3 evals/run-thread.py evals/threads/<thread>.md <transcript-dir> evals/.mappings/<run>.json <tag-a>:2 <tag-b>:2
```

Each `## Qn` heading takes a code fence with no language label. Vision turns can add an `images:` line before the fence, with paths relative to the thread. Pass only the thread, scoring rubric, and blind transcripts to scorers. Keep mappings and runner logs out of their input. Treat model-generated code as untrusted. The coder checker executes it in a subprocess with a timeout. Use a sandbox if you need to run untrusted transcripts.

## Verify changes

Match checks to the change. Use `bash -n build-studio.sh` for shell syntax and compile changed Python scripts for syntax. For script behavior, prefer a focused check with existing fixtures or a dry run, such as `python3 .claude/skills/role-shootout/shootout.py build <role> --dry-run`. For live model changes, inspect the installed tag and check GPU fit at the intended context on the target Mac.
