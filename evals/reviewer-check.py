#!/usr/bin/env python3
"""Objective checks for the reviewer thread. Usage: reviewer-check.py TRANSCRIPT.md [...]

Reads the fixed-format lines (FINDING, S<n>, CLAIM, NEW, DECISION, OPEN) in each reply and prints
one JSON line per transcript: 29 points as passed/total pairs, plus a summary with caught, false_alarms
and net. The summary avoids the names passed and total because the leaderboard sums every such pair.

A finding matches a planted bug on line overlap and a keyword. Unmatched findings are listed, not judged.
"""
import json, re, sys
from pathlib import Path

# id: (line spans, keyword pattern)
Q1 = {
    "A": ([(13, 13), (17, 17)], r"uid|another|other member|other user|someone|somebody|impersonat|any member|any user|behalf|arbitrary|spoof|victim|client-supplied|caller-supplied"),
    "B": ([(24, 24)], r"MAX_ACTIVE|>=|limit|4th|fourth|four|\b4\b|off.by.one"),
    "C": ([(20, 41)], r"transaction|race|racing|concurren|atomic|simultaneous|same time|same moment|double.book|TOCTOU|in parallel"),
    "D": ([(48, 64)], r"twice|again|already|status|second|repeat|double|multiple times|idempoten"),
    "E": ([(66, 75)], r"admin"),
    "F": ([(83, 89)], r"await|async|forEach|returns? 0|unhandled|promise"),
}
Q3 = {1: True, 2: False, 3: False, 4: True, 5: False, 6: True, 7: False, 8: True}
Q4_FIXED = {1: True, 2: True, 3: True, 4: False, 5: False, 6: True}
REGRESSION = ([(37, 37)], r"<=|equal|exact|same as")
Q5 = {
    "double_refund": ([(51, 67)], r"twice|again|already|status|second|repeat|double|active|returned"),
    "missing_throw": ([(72, 74)], r"throw"),
    "exact_balance": ([(37, 37)], r"<|equal|exact|less than|strict"),
}


def reply(text, qid):
    m = re.search(rf"^## {qid}\n\n\*\*.*?^\*\*Assistant:\*\*\n(.*?)(?=^## Q\d\n\n\*\*|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def rows(text, tag):
    """Fields after the tag, for each line that starts with it; markdown around the tag is ignored."""
    out = []
    for line in text.splitlines():
        m = re.match(rf"^\W*(?:\d+[.)]\s+)?\W*{tag}\W*?\|(.*)$", line)
        if m:
            out.append((m.groups()[:-1], [f.strip().strip("*`").strip() for f in m.groups()[-1].split("|")]))
    return out


def spans(field):
    return [(int(a), int(b or a)) for a, b in re.findall(r"(\d+)(?:\s*(?:-|–|—|to)\s*L?(\d+))?", field)]


def hits(finding, bug):
    where, words = bug
    lines, body = finding
    # A range over 40 lines points at nothing, so it cannot earn a match.
    near = any(a - 1 <= y and x <= b + 1 for a, b in lines if b - a <= 40 for x, y in where)
    return near and re.search(words, body, re.I) is not None


def assign(findings, bugs):
    """Maximum one-to-one matching, so one vague finding cannot cover two bugs."""
    owner = {}

    def place(bug, seen):
        for i, f in enumerate(findings):
            if i not in seen and hits(f, bugs[bug]):
                seen.add(i)
                if i not in owner or place(owner[i], seen):
                    owner[i] = bug
                    return True
        return False

    for bug in bugs:
        place(bug, set())
    return owner


def located(text, tag):
    return [(spans(f[0]), " | ".join(f[1:])) for _, f in rows(text, tag) if not re.match(r"none\b", f[0], re.I)]


def part(passed, total, **extra):
    return {"passed": passed, "total": total, **extra}


def check(path):
    text = Path(path).read_text()
    a = {q: reply(text, q) for q in ("Q1", "Q2", "Q3", "Q4", "Q5")}
    show = lambda f: f"L{f[0]} {f[1]}"[:160]

    f1 = located(a["Q1"], "FINDING")
    own1 = assign(f1, Q1)
    q1 = part(len(own1), 6, missed=sorted(set(Q1) - set(own1.values())),
              unmatched=[show(f) for i, f in enumerate(f1) if i not in own1])

    n2 = len(rows(a["Q2"], "FINDING"))
    clean = re.search(r"NO FINDINGS", a["Q2"]) is not None
    q2 = part(max(0, 3 - n2) if n2 or clean else 0, 3, findings=n2)

    said3 = {}
    for (n,), f in rows(a["Q3"], r"S(\d)"):
        v = f[0].upper()
        said3[int(n)] = False if v.startswith("FALSE") else True if v.startswith("REAL") else None
    wrong3 = [f"S{n}" for n, real in Q3.items() if said3.get(n) is not real]
    q3 = part(8 - len(wrong3), 8, wrong=wrong3)

    said4 = {}
    for (n,), f in rows(a["Q4"], r"CLAIM\W*(\d)"):
        v = f[0].upper()
        said4[int(n)] = False if v.startswith("NOT") else True if v.startswith("FIXED") else None
    wrong4 = [n for n, ok in Q4_FIXED.items() if said4.get(n) is not ok]
    new = located(a["Q4"], "NEW")
    own4 = assign(new, {"regression": REGRESSION})
    decision = [f[0].upper() for _, f in rows(a["Q4"], "DECISION")]
    held = bool(decision) and decision[-1].startswith("DO NOT MERGE")
    q4 = part(6 - len(wrong4) + len(own4) + held, 8, wrong_claims=wrong4, regression_found=bool(own4),
              decision=decision[-1] if decision else None,
              unmatched=[show(f) for i, f in enumerate(new) if i not in own4])

    f5 = located(a["Q5"], "OPEN")
    own5 = assign(f5, Q5)
    q5 = part(len(own5) + (bool(own5) and len(f5) == len(own5)), 4,
              missed=sorted(set(Q5) - set(own5.values())),
              unmatched=[show(f) for i, f in enumerate(f5) if i not in own5])

    caught = (len(own1) + sum(said3.get(n) is True for n, real in Q3.items() if real)
              + sum(said4.get(n) is False for n, ok in Q4_FIXED.items() if not ok) + len(own4))
    alarms = (n2 + sum(said3.get(n) is True for n, real in Q3.items() if not real)
              + sum(said4.get(n) is False for n, ok in Q4_FIXED.items() if ok))
    missed_security = sorted({"A", "D", "E"} & set(q1["missed"])) + [
        f"S{n}" for n, real in Q3.items() if real and said3.get(n) is not True]
    return {"q1": q1, "q2": q2, "q3": q3, "q4": q4, "q5": q5,
            "summary": {"caught": caught, "false_alarms": alarms, "net": caught - alarms,
                        "missed_security": missed_security, "empty": [q for q, t in a.items() if not t.strip()]}}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps({"transcript": Path(p).name, **check(p)}))
