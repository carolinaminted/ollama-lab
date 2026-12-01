---
name: role-shootout
description: Use when choosing which base model should power a local agent role - starting a new role (coder, reviewer, vision, chat), re-checking a role after new bases are pulled, or when asked "which base is best for X", "run the shootout", "compare all bases for X". Builds one system prompt on many bases plus a no-prompt twin of each, runs the role's frozen thread, and ranks them by objective checks, blind rubric score, prompt lift and speed.
---

# Role shootout

**A shootout screens. It does not attribute.** Many bases × one prompt tells you which 1–2 bases deserve a real A/B. The A/B and the promotion decision follow the `evaluating-local-models` skill (pre-flight, pass signal, n≥4). This is the pattern the `coder` role established on 2026-11-01. Fit and speed rules are in `../scout-models/reference/hardware-envelope.md`.

## 1. Set up the role (once per role)

In `modelfiles/<role>/`:
- `SYSTEM.txt`: the one system prompt every candidate gets
- `PARAMS.txt`: the `PARAMETER` lines every candidate gets (or pass `--params-from` an existing Modelfile)

The frozen thread is `evals/threads/<role>.md`: 5 `## Qn` turns with bare fences, and an answer key with planted traps (see `evaluating-local-models` → `reference/thread-design.md`). Freeze it before the first run.

Add an objective checker, `evals/<role>-check.py`, whenever any turn has a machine-checkable answer, i.e. code, counts, extraction or format. Pattern: `evals/coder-check.py`. The contract:
- it takes transcript paths and prints one JSON line per transcript: `{"transcript": "A.md", ...}`
- it reports every scored part as `{"passed": n, "total": m}`, **including on failure** (`passed: 0`). The leaderboard sums every nested passed/total pair.
- it treats model code as untrusted: `python3 -I` in a temp dir, with a timeout, and no network or arguments

## 2. Pick candidates

- Every pulled base that plausibly fits the role's speed floor and capabilities, plus anything new from `/scout-models`.
- Check fit at the role's `num_ctx` with `python3 .claude/skills/scout-models/fit.py <base> --ctx <n>`.

## 3. Generate and build

```sh
python3 .claude/skills/role-shootout/shootout.py gen <role> flint=flint:40b-a2b qwen27b=qwen3.8:27b ...
python3 .claude/skills/role-shootout/shootout.py build <role> --dry-run   # review, then without --dry-run
```

- Tags come out as `<role>-<alias>` and `<role>-<alias>-noprompt`.
- `gen` never overwrites existing Modelfiles, and the output is byte-identical to the hand-built `coder` Modelfiles.
- **The no-prompt twin is not optional.** It measures what the prompt adds on that base. A base whose lift is ≈0 or negative is ignoring the prompt.

## 4. Run in batches by size

`run-thread.py` interleaves sessions, and Ollama keeps recent models loaded. Two 80–100 GB models resident at once evict each other or spill to CPU. So:
- **Small batch:** all candidates under ~30 GB in one call.
- **Large batches:** one ≥60 GB base (prompted + noprompt) per call. Run `ollama stop <tag>` between batches.

```sh
python3 evals/run-thread.py --think low evals/threads/<role>.md <run_root>/<batch>/transcripts \
  evals/.mappings/<role>-<date>-<batch>.json <role>-flint:2 <role>-flint-noprompt:2 ...
python3 evals/<role>-check.py <run_root>/<batch>/transcripts/*.md > <run_root>/<batch>/objective.jsonl
```

- Put `<run_root>` in the session scratchpad. Mappings stay in `evals/.mappings/`, away from the scorers.
- Use n=2 per tag to screen. Finalists get n≥4 in the A/B.
- Set the think level per role and keep it the same across all candidates.

## 5. Score blind

For each batch, dispatch two `blind-scorer` agents in parallel (ids `s1`, `s2`) with the thread path and that batch's transcript paths only. Save their JSON to `<run_root>/<batch>/scores/<id>.json`.

If the `blind-scorer` agent doesn't exist yet in `.claude/agents/`, brief two general subagents with the rubric from `evaluating-local-models` → `reference/rubric-and-scoring.md`. Require the same JSON shape: `{"scorer", "dimensions", "scores": [{"label", "turn", "dimension", "score", "evidence"}]}`.

## 6. Rank

```sh
python3 .claude/skills/role-shootout/shootout.py leaderboard \
  --batch evals/.mappings/<role>-<date>-small.json:<run_root>/small \
  --batch evals/.mappings/<role>-<date>-nemotron.json:<run_root>/nemotron [--json <run_root>/leaderboard.json]
```

It sorts by objective % when a checker exists, otherwise by rubric. Read it as:
- **Objective %** and **Fid/Task** decide quality. Adh/Tone are usually fixable with the prompt.
- **Lift** vs `-noprompt`: a large positive lift means the prompt binds on this base.
- **tok/s** against the role floor. Shootout speed is indicative only, so use `/bench` for real numbers.

## 7. Hand off and clean up

- Write `evals/runs/<date>-<role>-shootout.md`: the leaderboard, the batches, the think level, the scorer blinding, and which 1–2 finalists go to the A/B.
- If the Notion Eval Runs database exists, add one row with Verdict `Refine` (screening is never `Ship`) and the report as its body.
- Finalists → A/B with `evaluating-local-models` → `/promote`.
- Losers → `/lab-status` to see reclaimable disk, then prune with confirmation. Keep their Modelfiles: they're cheap, and they're the record of what was tried.
