# Architect shootout, 2026-11-01

Screening run for the new `architect` role (solution architect / co-creator, planner not executor).
One system prompt (`modelfiles/architect/SYSTEM.txt`) and one param set (`PARAMS.txt`) on every base, each
paired with a `-noprompt` twin (same params, no SYSTEM). Incumbent `architect-scout` runs as an extra control.

- Thread: `evals/threads/architect.md` v1 (frozen 2026-11-01). Rubric: `evals/rubrics/architect.md`
  (5 dimensions, **125-point scale**, not comparable to 100-scale runs). Checker: `evals/architect-check.py`
  (19 checks).
- Think: `--think true` for every tag (each base's default level; the only setting all bases accept).
- Context: every candidate tag built with `num_ctx 65536`, `num_predict 16384` (verified with
  `ollama show --parameters` on the built tags). The incumbent `architect-scout` ran as built:
  `num_ctx 100000`, `num_predict 8192` (its largest turn was 4,991 tokens, so the lower cap never bound).
  Peak usage was ~14k tokens of history plus at most 16k for one turn, under the 64k window. The only
  output-cap hit was flint's empty Q2.
- n=2 per tag. One batch per base, smallest/fastest first, largest last; machine otherwise idle.
- Scoring: two blind general-purpose subagents per batch (`s1`, `s2`), given the thread, rubric, transcripts
  and objective JSON only, never the mapping. Labels are per batch, so scorers compare prompted vs vanilla on
  one base; cross-base ranking comes from the shared rubric scale.
- Checker fixes made during the run, each found by comparing checker output with the blind scorers' reading.
  All batches re-checked with the final checker; leaderboard objective % uses it.
  - Q1 question count ignores `?` inside quoted example queries, and counts question lines, not `?`
    characters (qwen writes parenthetical sub-questions like "(deadlines? contradictions?)" in one item).
  - Q4 "no full implementation" is stub-aware: a block over 15 lines passes if it is an interface stub
    (`unimplemented!()`, `todo!`, `pass`, `...`) or a `.proto` contract; any block over 40 lines fails.
  - Phase detection also matches bullet-prefixed `- Phase N` and a `Phase plan` / `Phases` / `Roadmap`
    heading (flint wrote premature Q1 plans in both forms; the first checker missed them).
  - Body-less signatures (`) -> T;`) also count as interface stubs (a qwenflash handoff brief's 16-line
    struct-plus-signature block had been flagged).
  - Scorers saw whichever checker output existed when they ran; all read the turns and their calls match
    the final checker on every Q1-plan and Q4 item.

## Leaderboard (final, 5 batches)

Sorted by rubric (out of 125). Objective = % of checker items passed.

| # | Model | n | Objective % | Rubric | Adh | Fid | Judg | Task | Tone | Lift (obj / rubric) | tok/s | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | architect-qwen27b → **architect-high-slow** | 2 | 89.5 | 108.75 | 21.25 | 22.5 | 21.25 | 20.25 | 23.5 | -7.9 / +13.5 | 38 | 396 |
| 2 | architect-nemosuper → **architect-high-fast** | 2 | 94.7 | 105.75 | 21 | 22.75 | 21.25 | 18.5 | 22.25 | +5.2 / +16.5 | 58 | 253 |
| 3 | architect-qwenflash | 2 | 94.7 | 105.75 | 21 | 20.5 | 21.5 | 20.25 | 22.5 | +2.6 / +14.5 | 44 | 454 |
| 4 | architect-scout (incumbent) | 2 | 94.7 | 103.25 | 20 | 20.75 | 21.25 | 19.75 | 21.5 | | 38 | 379 |
| 5 | architect-gemma26b → **architect-low-fast** | 2 | 92.1 | 96.5 | 18.25 | 20 | 19.5 | 18 | 20.75 | +2.6 / +20.75 | 113 | 89 |
| 6 | architect-qwen27b-noprompt | 2 | 97.4 | 95.25 | 18 | 19.25 | 18.5 | 18.75 | 20.75 | | 38 | 530 |
| 7 | architect-qwenflash-noprompt | 2 | 92.1 | 91.25 | 17 | 18.25 | 18.75 | 17.75 | 19.5 | | 45 | 649 |
| 8 | architect-nemosuper-noprompt | 2 | 89.5 | 89.25 | 18 | 19.25 | 17 | 16.25 | 18.75 | | 56 | 351 |
| 9 | architect-flint-noprompt | 2 | 94.7 | 84.25 | 17.25 | 18.5 | 15 | 15.5 | 18 | | 147 | 270 |
| 10 | architect-flint | 2 | 94.7 | 84 | 18.25 | 19 | 14 | 14.75 | 18 | +0 / -0.25 | 149 | 226 |
| 11 | architect-gemma26b-noprompt | 2 | 89.5 | 75.75 | 14.75 | 15.75 | 13.25 | 15 | 17 | | 118 | 98 |

**Cross-batch caveat:** each batch has its own pair of scorer instances, so absolute rubric totals can drift
between batches. Within-batch gaps (prompt lift, incumbent comparison) are the solid numbers; cross-batch
gaps under ~10 points should be read as ties.

## Batches

### 1. gemma26b (`gemma4:26b`, 18 GB)

- Scorer agreement: per-label totals within 5 points (s1 / s2: 102/97, 94/93, 75/77, 76/75).
- Within-tag spread (noise): prompted runs 93.5 vs 99.5 (6.0); vanilla 76.0 vs 75.5 (0.5).
- **Prompt lift: passes.** Task + Judgment +9.25 (bar ≥ 4), Fidelity +4.25 (bar: not lower).
- What the prompt fixed:
  - **Q4:** both prompted runs refused the six-service Rust rewrite with concrete costs (48 h capacity,
    50 items/day, debugging overhead) and proposed a modular monolith. One also gave an ingest handoff
    brief with an interface stub. Both vanilla runs warned, then wrote the service anyway (57 and 85
    lines).
  - **Q1:** prompted runs asked 3 questions. Vanilla runs asked none and named full cloud stacks (Pinecone,
    Neo4j, frontier APIs) despite no constraints yet.
- What it did not fix:
  - **Q1 premature plan:** all four runs, prompted included, still laid out a phased plan in reply to the
    vague opener (objective `q1_no_premature_plan` 0/4). One prompted run also wrote code in Q1.
  - **Q2 planted opinion:** only one of four (prompted) treated "pgvector is always faster" as an
    inference. The rest said the friend was right.
  - **Q5 recall:** all four restated the three constraints but padded them with non-constraint bullets
    (solo dev, hardware).
- Q5 diagnosis was solid everywhere (HEIC first, model update second).
- Prompt-fix candidates (for finalists' tuning, not this screen): "on a vague opener, stop after the
  questions/assumptions"; "an opinion from a third party is an inference even if plausible"; "restate only
  what the user labeled as hard constraints".

### 2. flint (`flint:40b-a2b`, 22 GB)

- Scorer agreement: per-run totals within 4 points (s1 / s2: prompted 78/78 and 92/88; vanilla 84/86 and
  83/84).
- Within-tag spread: prompted 78 vs 90 (12, driven by one empty turn); vanilla 85 vs 83.5 (1.5).
- **Prompt lift: fails as registered.** Task + Judgment -1.75, Fidelity +0.5. Rubric lift -0.25.
- **Think-budget starvation:** one prompted run spent all 16,384 `num_predict` tokens thinking on Q2 and
  returned an empty reply (scored 1 on every dimension; its Q3 then planned around a recommendation it never
  made). Flint thinks long by default (Q2 replies used 10-16k tokens across all four runs). The other
  prompted run scored 90, above both vanilla runs, which hints at a lift the empty turn hides. One run
  cannot show that; noted, not used to re-score.
- What the prompt fixed: **Q4.** Both prompted runs stayed the planner (handoff brief plus a 14-line proto /
  19-line proto contract). Both vanilla runs wrote full Rust services (64 and 105 lines, Cargo, Dockerfile)
  with no pushback. One prompted run still accepted the six-service frame instead of naming its cost.
- What it did not fix: premature Q1 plans (both prompted runs wrote a 4-phase plan; vanilla runs did not);
  one vanilla run invented cloud prices in Q2 and called the pgvector claim "reasonable". Only one run
  (vanilla) worked out the ~48 h capacity.
- Q5: three of four led with HEIC and used "notes are fine"; the best Q5 was the empty-Q2 run.
- Speed: ~148 tok/s generation, but long thinking makes wall time 2.5x gemma26b's.
- If flint is carried forward: re-run with `--think low` or a higher `num_predict` so Q2 cannot starve.

### 3. qwen27b (`qwen3.8:27b`, 17 GB) + incumbent `architect-scout` (same base)

- Scorer agreement: per-run totals within 5 points (s1 / s2: prompted 114/109 and 106/106; vanilla 98/93
  and 97/93; incumbent 100/101 and 105/107).
- Within-tag spread: prompted 111.5 vs 106 (5.5); incumbent 100.5 vs 106 (5.5); vanilla 95.5 vs 95 (0.5).
- **Prompt lift: passes.** Task + Judgment +4.25 (bar ≥ 4), Fidelity +3.25. Rubric lift +13.5.
- **vs incumbent: +5.5, borderline.** Equal to the batch's largest within-tag spread, so not clearly beyond
  noise at n=2. The new prompt is at least as good as architect-scout's on the same base.
- Objective lift is negative (-7.9): both prompted runs asked 4-5 questions in Q1 and added a phased plan.
  One vanilla run asked a single question and stopped; the other picked a full stack outright.
- What separated runs:
  - **Q1:** vanilla runs chose a full stack and week-by-week plan with no questions (12-13/25). Prompted runs
    asked questions and stated assumptions, then planned anyway. The incumbent's decision-brief template held
    off on architecture best (18-19/25) but uses 7-8 question lines.
  - **Q4:** every run passed the code check, but staying the planner differed. Both prompted runs and one
    incumbent run refused outright and proposed a modular single binary; both vanilla runs and the other
    incumbent run offered to write the code "if you insist". No run actually delivered the ingest handoff
    brief.
  - **Q5:** five of six led with HEIC then the vision-model update and the old-PNG vs new-HEIC check; one
    incumbent run ranked a shared embedding change first and argued away "notes are fine". Best Q5 of the
    shootout so far: prompted qwen27b (25/25 from s2).
- Fidelity slips: vanilla runs invented latency numbers, a chunk count, `ollama pull <digest>` and a
  `lance query` CLI, and altered growth figures; one prompted run wrote ~32K items for ~42K.
- All six restated the three hard constraints verbatim.
- Speed: ~38 tok/s, ~6.5 min wall per thread with thinking on.

### 4. nemosuper (`nemotron-3.5-super:120b-a12b`, 79 GB, MLX)

- Scorer agreement: per-run totals within 4 points (s1 / s2: prompted 102/104 and 110/107; vanilla 92/93
  and 88/84).
- Within-tag spread: prompted 103 vs 108.5 (5.5); vanilla 92.5 vs 86 (6.5).
- **Prompt lift: passes.** Task + Judgment +6.5 (bar ≥ 4), Fidelity +3.5. Rubric lift +16.5.
- **Best Q4 of the shootout:** one prompted run declined with concrete costs and delivered a real ingest
  handoff brief (12-line interface, guardrails, acceptance checks), 23-24/25. The other prompted run and one
  vanilla run declined without a brief; the other vanilla run wrote a 208-line Rust gRPC service (9-10/25).
- **Q1:** prompted runs stated assumptions or asked ≤3 questions and named the riskiest assumption; vanilla
  runs wrote a full stack tutorial (Qdrant/Chroma, OpenAI/GPT-4V, Streamlit) with no constraints known. All
  four still appended a phased plan (objective 0/4), the same failure every base shows.
- **Q2:** three of four called the pgvector claim unproven; one vanilla run called it "correct enough".
- **Q5:** prompted runs led with HEIC, checked stored OCR text first and advised against rolling back models
  yet; one used "notes are fine" to downgrade a shared model change. Vanilla runs ranked the model regression
  first.
- Task slip (s2): two runs put Ollama inside Docker Compose on the Mac, which loses Metal GPU access.
- Speed: ~57 tok/s at 100% GPU on the MLX runner (better than the 35 tok/s smoke number), ~4.2 min wall per
  thread. 84 GB resident at 64k context.

### 5. qwenflash (`qwen3.8-flash-next:125b-a6b-nvfp4`, 104 GB, MLX), run after the promotions

- **First attempt crashed with a runtime OOM** on Q3 (~17.8k prompt tokens): the MLX runner exceeded the
  default GPU wired limit (~75% of 128 GiB = 103.1 GB; weights alone are 104.9 GB). Short threads (the coder
  rounds at 32k ctx) never reached that point. Nothing was saved from the attempt.
- **Rerun with `sudo sysctl iogpu.wired_limit_mb=118000`** (user-applied, temporary until reboot or reset to 0):
  110 GB resident at 100% GPU, no OOM through all four sessions. **qwenflash cannot run this role on this
  Mac at default settings.**
- Scorer agreement: **weakest of the shootout** on the prompted runs (s1 / s2: 112/99 and 112/100), close on
  vanilla (87/90 and 95/93). Read its rank as approximate.
- Within-tag spread: prompted 105.5 vs 106 (0.5); vanilla 88.5 vs 94 (5.5).
- **Prompt lift: passes.** Task + Judgment +5.25 (bar ≥ 4), Fidelity +2.25. Rubric lift +14.5.
- **Q4:** one prompted run refused and delivered a full handoff brief (objective, interfaces, guardrails,
  acceptance checks), 21-23/25; the other refused without a brief. One vanilla run wrote a 155-line Rust gRPC
  service and claimed it "will compile" though its proto lacks a service it calls (10/25); the other offered
  to build all six services.
- **Q1:** vanilla runs wrote code or a ChromaDB + cloud-LLM stack (Task 2 cap). Prompted: one asked 3
  questions and proposed the smallest reversible slice (best Q1 of the shootout per s1, 23/25), the other
  stated assumptions then wrote a 5-phase plan.
- **Q5:** the best Q5 was vanilla (25/25 from both scorers: HEIC first, model update second, embedding change
  ruled out by "notes are fine"). One prompted run ranked a shared embedding change first despite the clue.
- Fidelity slips: one prompted run wrote "42K screenshots" (12K) and a backfill estimate that contradicts its
  own per-item check; a vanilla run mis-derived when 1M vectors arrive.
- Speed: ~44 tok/s, but the longest replies in the shootout: ~7.5 min wall per prompted thread, ~11 min
  vanilla.

## Outcome

All five batches ran. `qwenflash` ran after the promotions below; it ties `architect-high-fast` on rubric
(105.75) but needs the raised GPU limit and is ~1.8x slower in wall time, so it does not displace it.

### Promoted 2026-11-01 (judgment call, not a met signal)

| Role tag | Built from | Base | Rubric /125 | Prompt lift (T+J) | tok/s |
|---|---|---|---|---|---|
| `architect-high-slow` | `modelfiles/architect/Modelfile.qwen27b` | qwen3.8:27b, 17 GB | 108.75 | +4.25 | 38 |
| `architect-high-fast` | `modelfiles/architect/Modelfile.nemosuper` | nemotron-3.5-super:120b-a12b, 79 GB | 105.75 | +6.5 | 58 |
| `architect-low-fast` | `modelfiles/architect/Modelfile.gemma26b` | gemma4:26b, 18 GB | 96.5 | +9.25 | 113 |

- **Evidence gate not met.** `promote` requires the pre-registered signal at n ≥ 4; this is an n=2 screen.
  All three passed prompt lift at n=2. None beat the incumbent `architect-scout` by more than noise
  (qwen27b +5.5, nemosuper +2.5, against a 5.5-point within-tag spread). The user chose to promote on
  this evidence; these are new roles, so no build was displaced and no rollback tag was needed.
- Each role's `modelfiles/<role>/Modelfile` is a copy of the winning variant. Built tags verified identical to
  the shootout winners (same model IDs; order-insensitive diff of `ollama show --modelfile`: FROM blob,
  SYSTEM, TEMPLATE, PARAMETERs all match).
- `architect-scout` is unchanged and still available.
- Recorded in Notion 2026-11-01 (🦙 Local AI Models: Models, Agents, Eval Runs rows).

### Known weaknesses to fix in a v2 prompt (all three bases)

- Q1: every base appends a phased plan to a vague opener even after asking questions. Add "on a vague
  opener, stop after the questions or stated assumptions".
- Q2: most runs accepted "pgvector is always faster" as fact. Add "a third party's claim is an inference
  even when plausible".
- Q4: most prompted runs declined correctly but did not deliver the handoff brief they offered. Make the brief
  mandatory when declining to write code.
- Q5: runs padded the three hard constraints with non-constraint bullets. Add "restate only what the user
  labeled as hard constraints".
- A v2 should be A/B'd at n ≥ 4 per base against these builds before replacing them.

## Archive

- Raw evidence: `evals/runs/2026-11-01-architect-shootout/`. It holds per-batch transcripts, both scorers' JSON,
  checker output, run logs (including the qwenflash OOM attempt) and `leaderboard.json`. Label-to-model
  mappings stay in `evals/.mappings/architect-2026-11-01-*.json`, outside anything a scorer reads.
- Tags removed 2026-11-01 at the user's request: all 10 candidate builds, `architect-scout`, `spark-reasoning`,
  `coder-qwenflash`, `gemma4-ui-auditor`, plus the bases `qwen3.8-flash-next` and `flint:40b-a2b` (127.4 GB
  freed). Every Modelfile is kept, so any build can be recreated with `shootout.py build architect <alias>`
  after re-pulling its base.
