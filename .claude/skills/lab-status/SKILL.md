---
name: lab-status
description: Use when asking what state the local-model lab is in - "what's promoted", "what's loaded", "what can I delete", "how much disk would removing X free", "clean up old builds", "is the machine quiet" - and before benchmarks, shootouts or pruning. Reports roles, builds, stale builds, loaded models, and the disk a removal would actually free given shared weight blobs.
---

# Lab status

```sh
python3 .claude/skills/lab-status/lab_status.py                                   # full status
python3 .claude/skills/lab-status/lab_status.py --prune <role> --keep <tag> ...   # what could go, and what it frees
python3 .claude/skills/lab-status/lab_status.py --machine                         # one-line quiet check; runs at SessionStart
```

## Reading it

- **Machine:** loaded models (with % GPU and runner), whether a pull is running, free disk, and the real blob-store size against the sum of listed tag sizes. Listed sizes double-count shared weights. If anything is loaded or a pull is running, the machine is not quiet: don't run `/bench`.
- **Roles:** one row per `modelfiles/<role>/`.
  - *Promoted* means `Modelfile` exists and the `<role>` tag is installed.
  - *Not built* means a `Modelfile.<suffix>` with no `<role>-<suffix>` tag. Some older builds use other names (e.g. `gemma4-ui-auditor`); those show up under "Builds with no matching Modelfile".
  - *Stale* means the Modelfile was edited after the tag was built, so file and build have diverged. Diff `ollama show <tag> --modelfile` against the file before deciding which one is right. A blind rebuild can downgrade a scored build: on 2026-11-01, `spark-reasoning` was the `BUILT-118` prompt while its Modelfile held an older draft.
- **Bases:** builds share their base's weights, so removing builds alone frees close to nothing. **Real space comes back only when a base and every build on it go together.** Each base line gives that number and names the dependents.

## Pruning

1. Run `--prune <role> --keep <finalists…>`. It lists the candidates with exclusive bytes and prints `ollama rm` commands. It never runs them.
2. Show the user the list and the real GB freed. **Confirm before any `ollama rm`.** Removal is irreversible short of a re-pull or rebuild.
3. Keep the Modelfiles of removed builds. They're the record of what was tried, and a rebuild is one command.
4. If the Notion Models database exists, mark removed tags Status `Removed` with today's date. Lab rows are written without asking. Never delete the rows.
5. Offer to drop a whole base (base + dependents) only when no promoted role depends on it. The Bases section shows the dependents.
