---
name: scout-models
description: Use when looking for new local models to try for a role (coding, fast chat, review, vision, reasoning), when asked "what's new", "is there a better base for X", "should I pull Y", or "can I run Y on this Mac", and before any pull over ~20 GB. Finds recent Ollama and Hugging Face releases and filters them against the M5 Max 128 GB envelope before anything is downloaded.
---

# Scout models

Find candidates that are worth a pull for a specific role, and reject the ones that can't run well on this machine **before** spending a 100 GB download on them.

Read `reference/hardware-envelope.md` first. It's the fit rulebook.

## 1. Pin the role

Get these from the user or the role's Agents card in Notion (🦙 Local AI Models → Agents; IDs in `../CLAUDE.md`):
- what the role must do, and its frozen eval thread if one exists (`evals/threads/`)
- required capabilities: tools, vision, thinking, context length
- the speed floor, from the sizing guide in the envelope
- the current promoted build: the bar to beat

## 2. Search (one round, standard mode first)

- Ollama library: recently updated models matching the role (`ollama.com/library`, `ollama.com/search?o=newest`).
- Hugging Face: `mlx-community` and the major labs' recent releases with GGUF or MLX weights.
- Release notes or model cards for the top hits. Pull params, active params (MoE), context, license, quant variants and published sizes.

Stop as soon as you have 3–6 plausible candidates. Use extended search only if the standard results are thin or stale.

## 3. Filter against the envelope

For each candidate, decide and give the reason:

| Check | Reject when |
|---|---|
| Weights | Chosen quant > ~90 GB, or > working-set limit minus KV at the role's context |
| KV at role context | `fit.py --weights-gb … --layers … --kv-heads … --head-dim … --ctx <role ctx>` says DOES NOT FIT |
| Quant / runner | Only IQ2/IQ3 lookup quants available; prefer MLX / NVFP4 / Q4_K_M+ |
| Speed class | Dense > ~30B for a role whose floor is ≥60 tok/s (prefer low-active-param MoE) |
| Capabilities | Missing a required capability (tools, vision, thinking) |
| Already tried | A Notion Models row with Status Removed/Rejected, unless the release is new |

Use the config.json values (`num_hidden_layers`, `num_key_value_heads`, `head_dim`) for `fit.py`'s pre-pull mode.

## 4. Report

| Candidate | Tag / repo | Pull size | Active params | Fit at role ctx | Why it might beat the current build | Risk |
|---|---|---|---|---|---|---|

After the table:
- Rejected candidates, one line each with the reason.
- Exact pull commands for the shortlist. **Do not pull.** The user decides.
- If the Notion Models database exists, add each shortlisted candidate as a row: Kind Base, Status Active, Notes "scouted YYYY-MM-DD, not pulled: <reason>". Lab rows are written without asking.

## After a pull

- Run `/bench <tag>` for measured speed, memory and % GPU.
- Run `/role-shootout` to put the new base against the current ones on the role's frozen thread.
