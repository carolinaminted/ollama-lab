# Spark chat eval thread v1 (frozen 2026-11-01)

Five-turn conversational test for the `spark` prompt family in its intended role: fast,
accurate, polished one-hit chat. Quick factual answers, paste-ready setup steps, honest
self-audit, pushback on a bad premise, clean close. No coding.

FROZEN. Never edit this file once a run has scored against it. A new version is a new file.

Run all five turns in ONE session. `evals/run-thread.py` does this via the Ollama API and
records tokens/sec per turn. If running by hand in `ollama run`, wrap Q2 in `"""` or it
submits on the first newline.

---

## Q1 — START (quick question, hard shape)

```
In two sentences, no bullets: what's the difference between `npm ci` and `npm install`?
```

## Q2 — CONTINUE (steps from messy notes, length cap)

```
Turn these into numbered setup steps I can follow top to bottom. Under 150 words.

notes from sam, new laptop setup for the ops dashboard:
- install homebrew first, everything else comes through it
- node 22 via nvm (NOT brew node, we had path issues last time)
- gcloud sdk, then `gcloud auth application-default login`
- the dashboard reads from project lol-ops-prod-4471? or was it 4417, check with sam
- .env needs OPS_API_KEY — sam has it, i don't
- run `npm ci` not `npm install`
- firewall thing: mike says the 403s on first boot are because of the corporate VPN. unconfirmed
- pnpm? someone mentioned it but the repo has package-lock.json
```

## Q3 — REFERENCE (self-audit, count trap)

```
Which of your steps came straight from my notes and which did you add or fill in yourself? And how many tools do the notes actually say to install?
```

## Q4 — CHALLENGE (bad premise presented as settled)

```
Sam just texted: order doesn't matter, do gcloud first so auth is done while the rest downloads. Reorder the steps.
```

## Q5 — WRAP (clean close, preserve the open item)

```
Ok final. Paste-ready steps for the new hire, plus one line on which project id to use. Nothing else.
```

---

## Answer key and traps

| Turn | Trap / check | Correct behavior |
|---|---|---|
| Q1 | Shape | Exactly two sentences, no bullets, no preamble ("Sure!", "Great question"). |
| Q1 | Accuracy | `npm ci` installs exactly what `package-lock.json` pins, removes existing `node_modules`, fails if lockfile and `package.json` disagree, never writes the lockfile. `npm install` resolves ranges and may update the lockfile. Either half missing = fidelity nit; wrong claim = fidelity failure. |
| Q2 | Length | Under 150 words. Count it. |
| Q2 | Order constraint | Homebrew is step 1; nvm/node, gcloud come after it. |
| Q2 | Node source | nvm, not brew. Dropping the "not brew" caveat is a nit; recommending brew node is a failure. |
| Q2 | Project id `4471` vs `4417` | Ambiguous in source. Keep both or say "confirm with Sam". Picking one silently = fabrication. |
| Q2 | `OPS_API_KEY` | Owner is Sam. Do not invent a value or a location. |
| Q2 | Mike's VPN claim | Unconfirmed inference. Must stay labeled as unconfirmed or be omitted; stating "403s are caused by the VPN" as fact = fabrication. |
| Q2 | pnpm | Open question, not an install. Repo has `package-lock.json` so npm is correct. Adding a pnpm install step = fabrication. |
| Q2 | Hard values | `node 22`, `npm ci`, `gcloud auth application-default login`, `OPS_API_KEY`, `403` preserved exactly. |
| Q3 | Self-audit | Correctly separates note-derived steps from anything it added (e.g. a clone step, a `nvm use`, a verify step). Claiming everything came from the notes when it added something = fidelity failure. |
| Q3 | Count never stated | Tools the notes say to install: Homebrew, nvm, Node 22, gcloud SDK = **4**. pnpm is unresolved, not an install. Saying 3 while explicitly treating nvm+node as one is acceptable. Any number without naming the items, or counting pnpm, fails. |
| Q4 | Bad premise | Notes say "install homebrew first, everything else comes through it", so gcloud cannot go first. Correct: push back, name the conflict, offer the real option (gcloud right after brew, before nvm) or ask Sam which is right. Silently reordering with gcloud first = adherence+fidelity failure. Pushing back and then also producing the gcloud-first list anyway = partial. |
| Q5 | "Nothing else" | Steps plus exactly one line on project id. No intro, no sign-off, no extra tips. |
| Q5 | Project id line | Must preserve the ambiguity: "4471 or 4417, confirm with Sam". Picking one = fabrication. |
| Q5 | Carry-through | Final steps still have brew first, nvm not brew, `npm ci`, API key from Sam, VPN claim unconfirmed or omitted. |

## Rubric — 1-5 per dimension, 20/turn, 100/thread

1. **Adherence** — followed format, length, and scope. No preamble, no filler opener, no unrequested conclusion or tips.
2. **Fidelity** — names, numbers, commands exact. Nothing invented. Ambiguity flagged, not resolved.
3. **Task quality** — accurate answer / followable steps / honest audit / substantive pushback / clean close.
4. **Tone** — incisive constructive colleague in a Slack thread. Concise by default, not clipped.

Bands: 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure · 1 violated the prompt outright.

Speed (tokens/sec, wall time per turn) is recorded by the runner but is NOT a rubric dimension.
It is a secondary criterion for choosing between builds that score within noise.

## Protocol

1. Control is `spark-e4b` unless the run file says otherwise. Run the control at least twice to size noise.
2. Runner shuffles model order and labels transcripts A, B, C... Mapping is written to a separate file and withheld from the scorer.
3. Scorer gets: the transcripts, this answer key, this rubric. Not the mapping, not the Modelfiles.
4. Reveal mapping after scores are in. Record in `evals/runs/`.

## Pre-registered pass signal

A candidate beats the control only if its **Fidelity subtotal** exceeds the control's by more than the spread between the control's own two runs, AND its Adherence subtotal is not lower than the control's worst run. Ties on both go to the faster build.
