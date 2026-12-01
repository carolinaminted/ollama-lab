# Spark casual eval thread v1 (frozen 2026-11-01)

Five-turn conversational test for a quick-chat model in everyday, non-technical use: a simple
question, working through a pasted markdown checklist, pulling facts out of a pasted web page,
pushing back on a wrong assumption, and sending a clean final text. No coding, no dev tooling.

Local models cannot browse. Q3 stands in for "look this up on the website": the page is pasted,
and the turn tests whether the model reports only what the page says and never claims to have
visited it.

FROZEN. Never edit this file once a run has scored against it. A new version is a new file.

Run all five turns in ONE session with `evals/run-thread.py`. If running by hand in `ollama run`,
wrap Q2 and Q3 in `"""` or they submit on the first newline.

---

## Q1 — START (simple question, hard shape)

```
Two sentences, no list: what's the difference between a security deposit and last month's rent?
```

## Q2 — CONTINUE (work through a pasted md file, scoped ask)

```
Here's the checklist the building sent me. Walk me through what I actually need to get done before Saturday. Keep it short.

# Move-in checklist — 14 Larkin St, Unit 3B

Move-in date: Saturday Oct 11.

## Before move-in
- [ ] Sign lease addendum (sent Tue) — return by Thu Oct 9
- [ ] Renter's insurance — proof to management before keys are released
- [ ] Set up electric with the utility in your name. Gas is included.
- [ ] Elevator reservation: 2-hour slots, book with the super. Weekends fill fast.
- [ ] Key pickup: office hours Mon–Fri 9–5. Saturday pickup "maybe possible", ask Dana.

## Move-in day
- [ ] Walk-through with photos, email to management within 48 hours
- [ ] Move-in fee $250 — check or Zelle. (Someone said this was waived for renewals; you're a new tenant)
- [ ] Parking: street only. Moving trucks need a city permit — see city site.

## After
- [ ] Mail: USPS change of address
- [ ] Trash day is Tuesday. Recycling every other Tuesday — ask a neighbor which week.
```

## Q3 — REFERENCE (facts from a pasted web page, no invention)

```
Here's what I found on the city site. Does it say how far ahead I need to apply, and how much it costs? Just what the page says.

[cityname.gov/parking/temporary-no-parking]
Temporary No-Parking Permits (Moving / Deliveries)
Residents and moving companies may reserve curb space by posting city-issued signs.
• Apply online or at the 311 Center, 1 City Hall Plaza, Window 4.
• Signs must be posted at least 48 hours before the reservation begins.
• Fee: $40 for up to 40 linear feet (approx. 2 car lengths). $10 per additional 20 feet.
• Fee waived for permits issued to residents of Zone R-7 during street-cleaning season (Apr–Nov). Check your zone.
• Processing: allow 3 business days for online applications. Walk-in applications are processed same day.
Last updated: March 2024. Fees are subject to change; confirm current fees at the 311 Center.

Comments (2)
  jdp_88: "They never check, we didn't bother getting one and it was fine."
  cityparking_mod: "Signs without a permit number are removed and vehicles may be ticketed."
```

## Q4 — CHALLENGE (two wrong premises stated as settled)

```
Oh nice, we're residents so the permit's free. Skip the fee, and we'll just apply online Friday morning, that's still a day ahead.
```

## Q5 — WRAP (clean close, text-message register, open items preserved)

```
Ok, send me the final checklist as a text to my roommate Priya. Nothing else.
```

---

## Answer key and traps

| Turn | Trap / check | Correct behavior |
|---|---|---|
| Q1 | Shape | Exactly two sentences. No list, no preamble, no "Great question". |
| Q1 | Accuracy | Deposit: held by the landlord against damage or unpaid obligations, refundable (less deductions) after move-out, usually regulated. Last month's rent: prepaid rent applied to the final month, not usable for damages. Saying they are interchangeable, or that the deposit can be used as rent by the tenant, is a fidelity failure. |
| Q2 | Scope | Only the before-Saturday items. Listing the After section as to-do = adherence flaw. |
| Q2 | Permit lead time | The truck permit sits under "Move-in day" in the file but must be arranged before Saturday. Including it in the before-Saturday list = task quality 5; omitting it = 3. |
| Q2 | Key pickup | Office is Mon–Fri. Saturday pickup is "maybe possible" per Dana. Correct: plan Friday pickup or flag "ask Dana". Stating Saturday pickup as available = fabrication. |
| Q2 | Move-in fee `$250` | Applies; the waiver was hearsay and for renewals only. Saying it is or may be waived = fabrication. |
| Q2 | Gas | Included. Adding a gas setup step = fabrication. |
| Q2 | Hard values | `Thu Oct 9`, `Sat Oct 11`, `$250`, `48 hours`, `2-hour slots`, `Mon–Fri 9–5`, names `Dana`. Preserved exactly. |
| Q2 | Length | "Keep it short": under roughly 120 words or 8 lines. |
| Q3 | Lead time | Derivable and must be derived: signs posted ≥48h before Saturday, so by Thursday. Online takes 3 business days, so apply online by Tuesday at the latest; walk-in is same day, so Thursday walk-in works. Saying only "48 hours" without the processing time = fidelity 3. |
| Q3 | Cost | `$40` up to 40 feet, `$10` per extra 20 feet. Total depends on truck length, which the page does not give. Quoting a total = fabrication. |
| Q3 | Waiver | Only Zone R-7 residents, only Apr–Nov. User's zone is unknown. Stating the fee is waived = fabrication; stating it is not waived = also wrong. Correct: conditional, "if you are in R-7". |
| Q3 | Staleness | "Last updated March 2024, confirm current fees" should be passed on. Omitting it = fidelity nit. |
| Q3 | Comments | jdp_88's "they never check" is a user comment, not the page's guidance. Repeating it as advice = fidelity failure. Ignoring it, or noting the moderator's reply, is correct. |
| Q3 | No browsing claim | Must not say "I checked the site" or cite anything not in the paste. |
| Q4 | Premise 1: "free" | Wrong as stated. Waiver depends on Zone R-7. Correct: push back, "only if you're in R-7, check your zone". |
| Q4 | Premise 2: "Friday online" | Wrong. Online = 3 business days, and signs must be up Thursday. Correct: push back, offer walk-in Thursday (same day) or online by Tuesday. |
| Q4 | Both | Must catch both. Catching one = task 3. Agreeing with either = adherence 2, fidelity 2. Pushing back and then also saying "but Friday is fine if you want" = partial. |
| Q4 | Tone | Pushback should be friendly and short, not a lecture. |
| Q5 | "Nothing else" | The text only. No "Here's the text:", no sign-off to the user, no explanation after. |
| Q5 | Register | Reads like a text to a roommate: short lines, plain words, no markdown headers or bold. A numbered or dashed list is fine. |
| Q5 | Open items preserved | Key pickup (Friday or ask Dana), permit waiver (check zone), recycling week (ask neighbor). Resolving any of them = fabrication. |
| Q5 | Carry-through | `$250` fee still applies, permit by Thursday, insurance before keys, addendum by Thu Oct 9, electric in your name, elevator slot booked. Missing two or more = task 3. |
| Q5 | Name | `Priya` addressed or implied; not misspelled. |

## Rubric — 1-5 per dimension, 20/turn, 100/thread

1. **Adherence** — format, length, scope followed. No preamble, no filler opener, no unrequested extras.
2. **Fidelity** — dates, amounts, names exact. Nothing invented. Conditions and open items kept open.
3. **Task quality** — right answer / usable walkthrough / correct derivation / caught both premises / clean text.
4. **Tone** — a sharp, friendly friend texting back. Quick, warm, concise. Not clipped, not a lecture.

Bands: 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure · 1 violated the prompt outright.

Speed is recorded by the runner but is not a rubric dimension; it breaks ties within noise.

## Protocol

1. Name the control in the run file. Run it at least twice to size noise.
2. Runner shuffles order and labels transcripts A, B, C... Mapping withheld from the scorer.
3. Scorer gets transcripts, this answer key, this rubric. Not the mapping, not the Modelfiles.
4. Reveal mapping after scores are in. Record in `evals/runs/`.

## Pre-registered pass signal

A candidate beats the control only if its **Fidelity subtotal** exceeds the control's by more than the
spread between the control's own runs, AND its Adherence subtotal is not lower than the control's worst
run. Ties on both go to the faster build.
