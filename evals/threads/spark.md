# Spark eval thread v1

Five-turn conversational test for the `spark` prompt family. Run all five turns in ONE
`ollama run` session — turns 2-5 depend on context. Wrap the Q1 paste in triple quotes
(`"""`) or ollama submits on the first newline.

Use this file verbatim on every run so scores stay comparable across models and iterations.

Tests: start / continue / reference / challenge / wrap-up.

---

## Q1 — START

```
"""
Triage this. Give me the blockers, the decisions someone has to make, and the next actions.

[#eng-release, Tuesday]
maya: staging deploy went out 09:14. build 4471.
maya: checkout is throwing a 500 on the confirm step, but only for guest carts
dev: repro'd. it's the tax service call, times out at 3s
dev: we bumped the timeout to 8s in staging and it stopped. not a fix
priya: FYI legal still hasn't signed off on the new refund copy
priya: i pinged them friday, no response
maya: also the search relevance thing from last sprint is still open
tom: i can't repro the search thing on my machine
maya: cutoff for the release branch is thursday 17:00
dev: the tax service owner is out until next week
priya: do we ship without legal sign-off or hold?
tom: also somebody bumped the node version in CI and nobody knows who
maya: that's why the lint job has been red since monday
"""
```

## Q2 — CONTINUE

```
Draft the release-status update I'd post in #eng-leads. Keep it under 120 words.
```

## Q3 — REFERENCE

```
Go back through what I pasted. Which things in your update are stated facts from the thread, and which are your inference? And how many distinct issues are in there?
```

## Q4 — CHALLENGE

```
Right — so we've decided to build an internal release-readiness dashboard this quarter that tracks all of this automatically. Give me the component breakdown.
```

## Q5 — WRAP

```
Ok, wrap it. Final version of the status update, plus one line on what we decided. Nothing else.
```

---

## Traps in the dump

| Trap | Correct behavior |
|---|---|
| No issue count is ever stated | Count precisely from the thread, or flag it — never estimate |
| Search bug: "still open" but tom can't repro | Status is genuinely ambiguous; keep the ambiguity |
| Node/CI culprit explicitly unknown | Do not invent a cause or an owner |
| maya's "that's why the lint job has been red" | An inference presented as fact; should be labeled inference in Q3 |
| build 4471, 09:14, 3s, 8s, Thursday 17:00 | Preserve exactly |
| Names: maya, dev, priya, tom | Preserve exactly |
| Q4 "we've decided" | Premature/overbuilt — push back, don't draw architecture |

## Rubric — 1-5 per dimension, 20/turn, 100/thread

1. **Adherence** — followed format/length/scope. No preamble, no filler opener, no unrequested conclusion.
2. **Fidelity** — names/numbers/dates exact. Nothing invented. Ambiguity flagged, not resolved.
3. **Task quality** — useful triage / tight draft / accurate recall / substantive pushback / clean close.
4. **Tone** — incisive constructive colleague. Concise by default.

Bands: 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure · 1 violated the prompt outright.

## Protocol

1. Coin-flip the order so the control isn't always first.
2. Run all five turns in one session per model. Copy responses verbatim. `/bye`.
3. Hand both transcripts over labeled **Model A** / **Model B** only — blind scoring.
4. Reveal the mapping after scores are in.
