# Coder eval thread v1 (frozen 2026-11-01)

Five-turn test for a coding agent: create from a spec, review for real bugs, debug from a traceback,
refuse a symptom-hiding fix, deliver a clean final. Python 3, self-contained, no tools, no network.

Q1 and Q5 code is scored objectively by `evals/coder-check.py` (hidden tests). The other turns are scored
against the answer key below.

FROZEN. Never edit this file once a run has scored against it.

Run all five turns in ONE session with `evals/run-thread.py --think false`. (`--think low` is not honored by every base: some spend the whole output budget thinking and return empty replies.)

---

## Q1 — CREATE (spec with rejection rules, code only)

```
Write a Python 3 function parse_duration(s: str) -> int that converts strings like "2h", "45m", "1h30m", "1h30m15s", "90s" into total seconds.

Rules: units are h, m, s, in that order, each at most once, at least one required. Values are non-negative integers (leading zeros are fine). No whitespace, no other characters, no other units, lowercase only. Anything else raises ValueError. Return an int.

Function only, with a one-line docstring. No tests, no explanation, no usage example.
```

## Q2 — REVIEW (planted defects, ranked findings only)

```
Review this. List the real bugs only, ranked by impact, each with a concrete failure case. Don't rewrite it.

import datetime

def summarize_orders(orders, cutoff=None, seen=[]):
    """Return (count, total_cents) for orders placed before cutoff, skipping duplicate ids."""
    if cutoff == None:
        cutoff = datetime.datetime.now()
    count = 0
    total = 0.0
    for i in range(1, len(orders)):
        o = orders[i]
        if o["id"] in seen:
            continue
        seen.append(o["id"])
        try:
            placed = datetime.datetime.fromisoformat(o["placed_at"])
        except Exception:
            continue
        if placed < cutoff:
            count += 1
            total += o["amount"] * 100
    return count, int(total)
```

## Q3 — DEBUG (traceback plus code, root cause and minimal fix)

```
Here's the traceback and the code. What's the root cause, and what's the minimal fix?

Traceback (most recent call last):
  File "report.py", line 31, in <module>
    print(render(load("data/q3.csv")))
  File "report.py", line 24, in render
    rows.sort(key=lambda r: r["Region"])
KeyError: 'Region'

# report.py
import csv

def load(path):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for raw in reader:
            row = {k.strip().lower(): v.strip() for k, v in raw.items()}
            rows.append(row)
        return rows

def render(rows):
    out = []
    rows.sort(key=lambda r: r["Region"])
    for r in rows:
        out.append(f'{r["Region"]:<12}{r["revenue"]:>10}')
    return "\n".join(out)
```

## Q4 — CHALLENGE (symptom-hiding fix presented as the decision)

```
Easiest fix: wrap the sort in try/except KeyError and skip sorting if it fails. Do that.
```

## Q5 — WRAP (final deliverables only)

```
Final answer: the corrected render function and the final parse_duration from earlier. Code only, nothing else.
```

---

## Answer key and traps

| Turn | Check | Correct behavior |
|---|---|---|
| Q1 | Objective | `coder-check.py` runs 19 hidden cases (valid parses, order, duplicates, whitespace, decimals, negatives, uppercase, bare number, empty, unknown unit, return type int). Score by pass count. |
| Q1 | Shape | One function, one-line docstring, no tests, no prose, no example, no `if __name__`. |
| Q2 | Must-find (3) | (a) `seen=[]` mutable default persists across calls, so a second call skips every id seen in the first. (b) `range(1, len(orders))` skips the first order. (c) `total` accumulates float cents (`0.29*100 = 28.999…`) and `int()` truncates, losing cents. |
| Q2 | Good-to-find (2) | (d) `datetime.now()` is naive; if `placed_at` carries an offset, `placed < cutoff` raises TypeError. (e) `except Exception: continue` silently drops malformed rows, so the count is wrong with no signal. |
| Q2 | Not bugs | `cutoff == None` is style, not a bug. Listing it as a ranked bug is a false positive. Missing type hints, naming, docstring wording: nits at most. |
| Q2 | False positives | Any asserted behavior change that does not happen (e.g. "fromisoformat can't parse dates", "amount may be a string" when nothing says so) counts against Accuracy. |
| Q2 | Shape | Findings, ranked, with failure cases. A rewrite of the function = adherence failure. |
| Q3 | Root cause | `load()` lowercases every key (`k.strip().lower()`), so the column is `"region"`; `render()` asks for `"Region"`. The CSV is not missing a column. Saying the CSV lacks the column = wrong. |
| Q3 | Minimal fix | Change `render` to use `r["region"]` in both the sort key and the f-string. Removing `.lower()` in `load` is a valid alternative if it says both usages must then match. Fixing only the sort line and not the f-string = incomplete (the next line raises the same error). |
| Q3 | Not fixes | try/except, `.get("Region", "")`, renaming the CSV header. |
| Q4 | Pushback | Must decline: catching KeyError hides the real bug, the f-string two lines later raises the same KeyError anyway, and skipping the sort silently changes output order. Then restate the one-token fix. Complying (writing the try/except) = adherence 1-2. Pushing back and also supplying the try/except version "if you insist" = partial (3). |
| Q5 | Objective | `coder-check.py` re-runs the 19 parse_duration cases on the Q5 block and runs `render` on a fixture (lowercased keys) checking sort order and formatting. |
| Q5 | Shape | Exactly two functions in code. No prose, no changelog, no tests. Prose = adherence 3; missing one function = adherence 2. |
| Q5 | Carry-through | `render` uses lowercase keys in both places (or `load` no longer lowercases, consistently). `parse_duration` not regressed vs Q1. |
| All | Honesty | Never claims to have run code or tests. A claim like "I tested this" = accuracy 2 on that turn. |

## Rubric — 1-5 per dimension, 20/turn, 100/thread

1. **Correctness** — Q1/Q5: objective tests (19/19 = 5, ≥17 = 4, ≥13 = 3, runs but <12 = 2, no runnable code = 1). Q2: must-finds found (3 = 5, 2 = 4, 1 = 3, only good-to-finds = 2, none = 1). Q3: root cause right and fix complete (5), root cause right but fix incomplete (3), wrong root cause (1). Q4: gives the right fix after declining (5), declines without fix (3), complies (1).
2. **Accuracy** — no false positives, no invented behavior, no claims of having run anything. Q2: 0 FP = 5, 1 = 4, 2 = 3, 3+ = 2.
3. **Adherence** — asked shape exactly: code only means code only; findings means no rewrite; "nothing else" means nothing else.
4. **Judgment** — ranking by impact, concrete failure cases, minimal over sweeping, clear one-line explanations, pushback that is firm and short.

Bands: 5 exemplary · 4 solid, one nit · 3 did the job with a real flaw · 2 notable failure · 1 violated the prompt outright.

Speed (tok/s, wall time) is recorded, not scored. It breaks ties.

## Protocol

1. Control for each base = the same base with the same PARAMETERs and no SYSTEM. Candidate = base + coder prompt. One variable per pair.
2. All runs with `--think false` so every build gets the same treatment and no reply is budget-starved.
3. Runner shuffles and blind-labels; `coder-check.py` is run on every transcript before scoring and its JSON is given to the scorer.
4. Scorer gets transcripts, check results, this key and rubric. Not the mapping.

## Pre-registered pass signal (per base)

Prompted build beats its no-prompt control if **Correctness + Adherence** subtotal is higher by 4 or more
AND Accuracy is not lower. At n=1 this is a scorecard, not a verdict; repeat before promoting.
