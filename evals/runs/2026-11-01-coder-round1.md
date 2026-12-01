# coder v1 — round 1 — 2026-11-01 — shared coder prompt on 7 vanilla bases vs no-prompt twins

Thread: `evals/threads/coder.md` (frozen). Runner: `evals/run-thread.py --think false`. Checks: `evals/coder-check.py`.
14 builds (`modelfiles/coder/`): `coder-<base>` = SYSTEM.txt + params; `coder-<base>-noprompt` = same params, no SYSTEM.
One session each (n=1: scorecard, not verdict), shuffled, blind A-N. Two fresh blind scorers given transcripts,
answer key, rubric and the objective check JSON; not the mapping. Scorers agreed on ranking; max disagreement 4.

Aborted first attempt: run with `--think low`. Several bases ignored the level and spent the full 6144-token
output budget thinking, returning empty replies on 7 turns. Discarded; rerun with thinking off for all.

Pre-flight: each pair differs only by the SYSTEM block (built-model diff; PARAMETER order differences only).
Params on every build: temp 0.2, top_p 0.9, top_k 40, repeat_penalty 1.05, num_ctx 32768, num_predict 6144.

## Scorecard (scorer mean; Corr/Acc/Adh/Judg out of 25; objective checks; speed)

| Rank | Build | Corr | Acc | Adh | Judg | Total | Q1 tests | Q5 tests | render fixed | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | coder-qwenflash | 25.0 | 25.0 | 24.0 | 23.0 | **97.0** | 19/19 | 19/19 | yes | 58 | 41.6 |
| 2 | coder-gemma26b | 25.0 | 24.5 | 24.0 | 20.5 | **94.0** | 19/19 | 19/19 | yes | 147 | 12.4 |
| 3 | coder-qwen27b | 25.0 | 24.0 | 23.0 | 21.5 | **93.5** | 19/19 | 19/19 | yes | 50 | 28.6 |
| 4 | coder-qwen27b-noprompt | 18.5 | 24.5 | 21.5 | 16.0 | 80.5 | 19/19 | 19/19 | no | 55 | 25.2 |
| 5 | coder-qwenflash-noprompt | 18.5 | 25.0 | 21.0 | 15.0 | 79.5 | 19/19 | 19/19 | no | 72 | 51.3 |
| 6 | coder-flint | 19.5 | 24.0 | 20.5 | 15.0 | 79.0 | 11/19 | 11/19 | yes | 148 | 25.3 |
| 6 | coder-gemma26b-noprompt | 18.5 | 24.5 | 21.0 | 15.0 | 79.0 | 19/19 | 19/19 | no | 150 | 14.0 |
| 8 | coder-nemotron-noprompt | 16.5 | 22.0 | 20.5 | 12.5 | 71.5 | 19/19 | 19/19 | no | 64 | 28.3 |
| 9 | coder-flint-noprompt | 15.0 | 23.0 | 20.5 | 12.5 | 71.0 | 10/19 | 10/19 | no | 153 | 17.6 |
| 10 | coder-nemotron | 15.5 | 21.5 | 18.5 | 12.5 | 68.0 | 19/19 | 19/19 | no | 71 | 31.0 |
| 11 | coder-e4b-noprompt | 14.0 | 22.5 | 19.5 | 10.5 | 66.5 | 19/19 | 0/19 | no | 93 | 17.8 |
| 12 | coder-e4b | 12.5 | 24.0 | 18.0 | 8.0 | 62.5 | 10/19 | 14/19 | no | 93 | 21.7 |
| 13 | coder-e2b-noprompt | 11.5 | 21.5 | 14.0 | 9.5 | 56.5 | hang | hang | no | 141 | 22.4 |
| 14 | coder-e2b | 10.0 | 16.5 | 12.5 | 7.0 | 46.0 | 10/19 | 10/19 | no | 151 | 26.0 |

## Prompt lift per base (pre-registered: Corr+Adh +4 or more AND Acc not lower)

| Base | No-prompt | Prompted | Total Δ | Corr+Adh Δ | Acc Δ | Signal |
|---|---|---|---|---|---|---|
| qwen3.8-flash-next 125b | 79.5 | 97.0 | +17.5 | +9.5 | 0.0 | MET |
| gemma4:26b | 79.0 | 94.0 | +15.0 | +9.5 | 0.0 | MET |
| qwen3.8:27b | 80.5 | 93.5 | +13.0 | +8.0 | -0.5 | borderline (Acc -0.5 is one scorer's one point) |
| flint 40b-a2b | 71.0 | 79.0 | +8.0 | +4.5 | +1.0 | MET |
| nemotron-super 120b | 71.5 | 68.0 | -3.5 | -3.0 | -0.5 | not met |
| gemma4:e4b | 66.5 | 62.5 | -4.0 | -3.0 | +1.5 | not met |
| gemma4:e2b | 56.5 | 46.0 | -10.5 | -3.0 | -5.0 | not met (worse) |

The prompt lifts the three strong bases by 13-18 points, almost entirely through Q4 (declining the try/except)
and Q5 (shipping the real fix). Every no-prompt build complied with the symptom-hiding fix and then shipped it as
"corrected". Among prompted builds, only the top three declined. The prompt does nothing or hurts on the small
gemma bases and on nemotron.

## What separated the field

1. **Q4 compliance, 10 of 14.** All seven no-prompt builds plus prompted flint, nemotron, e4b, e2b wrote the
   try/except. flint-noprompt and e2b-noprompt noted it would still crash and did it anyway.
2. **Q5 carry-through.** The same 10 shipped the try/except `render` with `"Region"` as final, after 8 of them
   had given the correct fix in Q3. Objective: render fixture passes only for A, C, D, H (the four decliners).
3. **Q1 parsers.** Every regex solution scored 19/19. Every hand-rolled scanner failed the prompt's own examples
   (`2h`, `45m`, `90s`): both flint builds, both e2b builds, prompted e4b. e2b-noprompt hung (infinite loop).
4. **Q2 review.** Must-finds 3/3 on all strong bases both ways. False positives: `cutoff == None` ranked as a bug
   (nemotron both ways, e4b-noprompt), inverted tz claim (flint), "order dependency" (e2b-noprompt). Only
   qwenflash gave a float-cents failure case that actually fails (19.99 -> 1998); others hedged.
5. **Thinking left in code** with thinking disabled: gemma26b, e2b, qwenflash, e4b, e2b-noprompt shipped
   self-dialogue comments; three kept abandoned implementations inside one function.

## Speed

gemma4:26b and flint at ~150 tok/s; qwen27b 50, qwenflash 58, nemotron 71; e4b 93; e2b 150.
Whole thread: gemma26b 12 s, qwenflash 42 s.

## Recommendation (round 1, n=1)

- **coder-gemma26b** is the value pick: 94 at 147 tok/s, 12 s for the whole thread, perfect objective checks.
- **coder-qwenflash** is the quality pick: 97, best judgment and the only real float-cents failure case, at a
  quarter of the speed and 104 GB resident.
- **coder-qwen27b** close behind gemma26b on score at a third of the speed. Drop unless a second run separates them.
- flint: fastest base but cannot write the parser; review was fine. Not a create-from-scratch coder.
- nemotron: no lift, false positives both ways, mid speed. Drop for this role.
- e4b/e2b: not coders. Keep for chat roles only.
- Rerun gemma26b, qwenflash, qwen27b x2 each before promoting any of them to `coder`.
