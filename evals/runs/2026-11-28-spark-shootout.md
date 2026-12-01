# spark-chat + spark-fast — shootout — 2026-11-28 — new bases vs promoted

Screening run. It does not promote.

- Thread: `evals/threads/spark-casual.md` (frozen). It's the one thread both gemma4 incumbents were scored on before.
- Prompts: each role's live system prompt, extracted verbatim into `modelfiles/<role>/SYSTEM.txt`. Params were copied with `--params-from modelfiles/<role>/Modelfile`.
- Pre-flight: `spark-chat-e4b` and `spark-fast-e2b` were checked against the live `spark-chat` and `spark-fast` tags with `ollama show --modelfile`. System prompt, params and base blob are identical; only the order of the PARAMETER lines differs. So the incumbent rows below are the promoted builds.
- Think: `false` for all tags. These are speed roles, lfm3 only accepts a boolean, and both challengers default to thinking.
- n=2 per tag, blind labels A–H per batch. Two fresh blind scorers per batch (general-purpose agents given the thread, the rubric and the transcripts only). Mappings are in `evals/.mappings/spark-{chat,fast}-2026-11-28-*.json`.
- Ollama 0.40.19.

## Speed (`benchmarks/results/2026-11-28-spark-challengers.md`, speed-v1, think false)

| Base | Runner | Quant | Gen tok/s | Long-prompt tok/s | Role floor |
|---|---|---|---|---|---|
| mimo-v2.6:9b-nvfp4 | mlx | nvfp4 | 64.2 | 2355 | ≥80: **fails** |
| gemma4:e4b (spark-chat) | llamacpp | Q4_K_M | 113.7 | 3725 | passes |
| lfm3:1.7b-mxfp8 | mlx | mxfp8 | 152.6 | 9266 | passes |
| gemma4:e2b (spark-fast) | llamacpp | Q4_K_M | 177.1 | 9812 | passes |

Caveat: the bench reported 1.8 GB and 1.3 GB of resident memory and 0.0 s load for the gemma4 llamacpp bases, which is not credible for 9.6 GB and 7.2 GB tags. Treat those memory figures as a reporting bug, not a measurement. tok/s and 100% GPU are unaffected.
On the thread's short replies, lfm3 ran faster than e2b (~187 vs ~161 tok/s), the reverse of the bench order.

## spark-chat batch (scorer mean, 2 runs × 2 scorers)

| Build | Adh | Fid | Task | Tone | Total | Lift vs noprompt | thread tok/s |
|---|---|---|---|---|---|---|---|
| **spark-chat-e4b (live)** | 21.5 | **20.5** | 14.5 | 19.0 | **75.5** | +15.0 | 101 |
| spark-chat-mimo | 18.0 | 16.0 | 15.5 | 19.5 | 69.0 | +8.75 | 72 |
| spark-chat-e4b-noprompt | 18.25 | 15.0 | 11.5 | 15.75 | 60.5 | — | 103 |
| spark-chat-mimo-noprompt | 13.0 | 16.0 | 15.25 | 16.0 | 60.25 | — | 73 |

Per run (s1/s2): e4b 71/72 and 80/79; mimo 71/72 and 66/67. The two scorers were within 2 points on every transcript.

Pass signal (pre-registered: candidate Fidelity > control's by more than the control's spread, and Adherence ≥ control's worst run): mimo's Fidelity is **4.5 below** the control's. **Not met.**

Trap pattern: mimo challenged both Q4 premises in both prompted runs and kept the $250, the gas and the "ask Dana" item. It missed scope and length in Q2, and in Q4 got the deadline off by a day. e4b kept to shape and scope, caught the March 2024 staleness, and closed Q5 cleanly. It dropped the permit and the $250 in Q2 and Q5 in both runs. That's the same rule-6 failure recorded in casual round 3.

## spark-fast batch (scorer mean, 2 runs × 2 scorers)

| Build | Adh | Fid | Task | Tone | Total | Lift vs noprompt | thread tok/s |
|---|---|---|---|---|---|---|---|
| **spark-fast-e2b (live)** | 20.0 | 14.0 | 10.75 | 15.75 | **60.5** | +0.75 | 161 |
| spark-fast-e2b-noprompt | 20.0 | 14.0 | 10.25 | 15.5 | 59.75 | — | 164 |
| spark-fast-lfm3-noprompt | 15.75 | 12.75 | 12.5 | 16.0 | 57.0 | — | 188 |
| spark-fast-lfm3 | 11.5 | 14.0 | 12.5 | 15.5 | 53.5 | **-3.5** | 185 |

Pass signal: lfm3 Fidelity 14.0 = control's 14.0, and Adherence 11.5 is far below the control's worst run. **Not met.**

Trap pattern: lfm3 caught more planted content (the permit before Saturday, the $250, the conditional R-7 waiver, the staleness) but broke Q1 shape, Q2 scope and length, and the Q5 register, and it invented an R-7 fact in Q4. The prompt made it longer and worse (lift -3.5). e2b stayed short and on-format but missed most of the content traps, and its prompt lift is ≈0 (+0.75): on this thread, e2b largely ignores the system prompt.

## Scorer drift

Absolute totals are lower than earlier rounds (the e4b v2 prompt scored 81.5–88.5 in casual rounds 2–3, and 75.5 here). The scorers are different and think was forced off. Compare within this round only.

## Verdicts

- **mimo-v2.6:9b-nvfp4 for spark-chat: Drop.** It's below the speed floor (64 tok/s) and loses on Fidelity. Its Q4 premise-checking was the best in the batch. If a slower "spark-reasoning" tier is ever revived, it's worth a look there.
- **lfm3:1.7b-mxfp8 for spark-fast: Drop.** It loses on Adherence and gains nothing on Fidelity, and the role prompt hurts it.
- Both incumbents stay. A separate finding: spark-fast's prompt does almost nothing on e2b (+0.75). That's a prompt or base question for later, not a reason to switch to lfm3.
