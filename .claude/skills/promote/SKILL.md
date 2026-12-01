---
name: promote
description: Use when a local model build wins and should become the production build for its role - "promote X", "ship this build", "make X the new spark-chat", "roll back X" - and when recording a promotion that already happened. Gates on eval evidence, keeps a rollback tag, rebuilds the role from its Modelfile, proves the built model matches the winner, and updates the record.
---

# Promote

The production build for a role is the tag `<role>`, built from `modelfiles/<role>/Modelfile`. Promoting means making that file and that tag the winner, keeping the previous build recoverable, and recording why.

## 1. Gate on evidence

Find the deciding eval: the Notion Eval Runs row if that database exists (🦙 Local AI Models; IDs in `../CLAUDE.md`), otherwise `evals/runs/*.md`.
- **Pass:** the pre-registered pass signal was met at n≥4 per build (`evaluating-local-models`).
- **Not met** (Promising, Refine, n<4): say so plainly, quote the numbers, and stop. The user can still decide to promote. Record that it was a judgment call with the evidence it rested on. Never present it as a met signal.
- A shootout alone never qualifies. It screens; it doesn't attribute.

## 2. Keep a rollback

If a `<role>` tag already exists:
- `ollama cp <role> <role>-rollback-<YYYYMMDD>`. It shares blobs, so it costs almost no disk.
- Snapshot what was actually built: write the output of `ollama show <role> --modelfile` to `modelfiles/<role>/Modelfile.BUILT-<score>` with the Write tool, where the score is the previous build's eval score, or `prev` if none. `guard-lab.sh` allows creating a new snapshot but blocks shell redirects into `BUILT-*` and any edit to an existing one.

## 3. Install the winner

1. Copy the winning variant's Modelfile to `modelfiles/<role>/Modelfile`, e.g. `Modelfile.<alias>` from a shootout or the candidate's file from an A/B.
2. `ollama create <role> -f modelfiles/<role>/Modelfile`
3. **Prove the built model is the winner.** Use `python3 evals/preflight.py <winner-tag> <role> --expect-identical` if that script exists. Otherwise diff `ollama show --modelfile` of both, ignoring the 3-line generated header: system prompt, parameters, template and FROM blob must match. Any difference means stop and fix it before recording anything.

## 4. Record

- **Notion** (if the databases exist; lab rows are written without asking):
  - Models: the winner tag gets Status Promoted, the old build Rolled back.
  - Agents: the role's `Promoted build`, `Last verified` = today.
  - **Confirm first** before rewriting the Agents card body (Use for / Best at / Not great at / Prompting / How to invoke). Draft it from the eval evidence and show the diff.
- **If the databases don't exist yet:** report the promotion and add it to the parking-lot list for backfill. Don't create the databases from this skill.
- Tell the user, in one line each: the new build and its base, the rollback tag, and the evidence it rests on.

## Rollback

`ollama cp <role>-rollback-<date> <role>`, restore `Modelfile` from the snapshot, then record it as a promotion of the rollback build (Models: Rolled back ↔ Promoted).
