# Speed prompt set v1 (frozen 2026-11-01)

Independent single-turn prompts for `/bench`. They measure speed and memory, not quality.
Q3's `{{filler:N}}` expands to N deterministic words in `bench.py`, so the prompt-processing
load is the same on every run.

FROZEN. A changed prompt set is a new file.

---

## Q1 — short answer

```
In one sentence: what does a hash map do?
```

## Q2 — long generation

```
Write a 400-word explanation of how a write-ahead log makes a database crash-safe. Plain prose, no headings.
```

## Q3 — long context (prompt processing)

```
Below is a service log. Reply with only the count of lines whose status is not 200.

{{filler:6000}}
```
