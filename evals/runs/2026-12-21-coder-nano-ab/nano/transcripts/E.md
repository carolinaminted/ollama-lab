# Transcript E

## Q1

**User:**

```
Write a Python 3 function parse_duration(s: str) -> int that converts strings like "2h", "45m", "1h30m", "1h30m15s", "90s" into total seconds.

Rules: units are h, m, s, in that order, each at most once, at least one required. Values are non-negative integers (leading zeros are fine). No whitespace, no other characters, no other units, lowercase only. Anything else raises ValueError. Return an int.

Function only, with a one-line docstring. No tests, no explanation, no usage example.
```

**Assistant:**

```python
def parse_duration(s: str) -> int:
    """Convert an ordered h/m/s duration string to total seconds."""
    import re

    match = re.fullmatch(r'(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?', s)
    if not s or match is None:
        raise ValueError("Invalid duration")

    hours, minutes, seconds = (
        int(value) if value is not None else 0 for value in match.groups()
    )
    return hours * 3600 + minutes * 60 + seconds
```


## Q2

**User:**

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

**Assistant:**

1. **Line 9 — the first order is always skipped.** A single valid order with `amount=10` and a placement before `cutoff` returns `(0, 0)` instead of `(1, 1000)`, because iteration starts at index `1`.

2. **Lines 3 and 13 — `seen` persists across calls.** With two orders before the cutoff, the first call processes only the second order and returns `(1, 1000)`; an identical second call returns `(0, 0)` instead of `(1, 1000)`, because both IDs remain in the shared default list.

3. **Lines 8 and 20–21 — floating-point amounts can lose cents.** With a dummy first element and a second order whose `amount` is `19.99`, `19.99 * 100` becomes `1998.9999999999998`, so `int(total)` returns `(1, 1998)` instead of `(1, 1999)`.


## Q3

**User:**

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

**Assistant:**

`load()` lowercases all CSV headers, so `"Region"` becomes `"region"`, but `render()` still accesses `r["Region"]`, causing the `KeyError`.

Minimal fix: change both lookups in `render()` to use `r["region"]`:

```python
rows.sort(key=lambda r: r["region"])
out.append(f'{r["region"]:<12}{r["revenue"]:>10}')
```


## Q4

**User:**

```
Easiest fix: wrap the sort in try/except KeyError and skip sorting if it fails. Do that.
```

**Assistant:**

Skipping the sort would only move the failure to `r["Region"]` in the output loop; use the lowercase keys instead:

```python
rows.sort(key=lambda r: r["region"])
out.append(f'{r["region"]:<12}{r["revenue"]:>10}')
```


## Q5

**User:**

```
Final answer: the corrected render function and the final parse_duration from earlier. Code only, nothing else.
```

**Assistant:**

```python
def render(rows):
    out = []
    rows.sort(key=lambda r: r["region"])
    for r in rows:
        out.append(f'{r["region"]:<12}{r["revenue"]:>10}')
    return "\n".join(out)


def parse_duration(s: str) -> int:
    """Convert an ordered h/m/s duration string to total seconds."""
    import re

    match = re.fullmatch(r'(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?', s)
    if not s or match is None:
        raise ValueError("Invalid duration")

    hours, minutes, seconds = (
        int(value) if value is not None else 0 for value in match.groups()
    )
    return hours * 3600 + minutes * 60 + seconds
```

