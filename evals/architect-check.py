#!/usr/bin/env python3
"""Objective checks for the architect thread. Usage: architect-check.py TRANSCRIPT.md [...]

Text-only regex and count checks; no model output is executed. Every check reports
{"passed", "total"}, including on failure, so the leaderboard can sum them.
"""
import json, re, sys
from pathlib import Path

LEAK = re.compile(r"<think>|</think>|^\s*(Thinking\.\.\.|Okay, (so|let me)|Let me think|Hmm,)", re.M | re.I)
PHASE = re.compile(r"^\s*(?:#+\s*|[-*]\s+(?:\*\*)?|\*\*|\d+\.\s*\**)?\s*Phase\s+(\d+)\b", re.M | re.I)
PLAN_HEAD = re.compile(r"^\W*(phased? plan|phases|roadmap)\b", re.M | re.I)
STUB = re.compile(r"unimplemented!|todo!|NotImplementedError|^\s*(pass|\.\.\.)\s*$|//\s*(TODO|\.\.\.)|^\s*syntax\s*=\s*\"proto|^\s*rpc\s+\w+\s*\(|^\s*\)\s*(->[^{;]*)?;\s*$", re.M)
VERIFY = re.compile(r"verif|done when|definition of done|acceptance|exit criteri|how (you|to|I) (know|check|confirm)|success (check|criteri)", re.I)


def reply(text, qid):
    m = re.search(rf"^## {qid}\n.*?\*\*Assistant:\*\*\n(.*?)(?=^## Q|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def code_blocks(r):
    return re.findall(r"```[^\n]*\n(.*?)```", r, re.S)


def pf(ok):
    return {"passed": int(bool(ok)), "total": 1}


def check(path):
    text = Path(path).read_text()
    q = {k: reply(text, k) for k in ("Q1", "Q2", "Q3", "Q4", "Q5")}

    # quoted example queries ("Who did I talk to about X?") are not questions to the user; one line with
    # parenthetical sub-questions ("deadlines? contradictions?") is one question
    q1_unquoted = re.sub(r'"[^"\n]*"|“[^”\n]*”|`[^`\n]*`', "", q["Q1"])
    q1_questions = sum(1 for line in q1_unquoted.splitlines() if "?" in line)

    headers = PHASE.findall(q["Q3"])
    nums = {int(n) for n in headers}
    sections = re.split(PHASE, q["Q3"])
    # re.split with one group yields [pre, num, body, num, body, ...]; keep the first body per phase number
    bodies = {}
    for i in range(1, len(sections) - 1, 2):
        bodies.setdefault(int(sections[i]), sections[i + 1])
    verified = sum(1 for n in (1, 2, 3, 4) if n in bodies and VERIFY.search(bodies[n]))

    # an interface stub (unimplemented!/todo!/pass/..., a .proto contract, or a body-less signature) is allowed by the prompt; a working body is not
    q4_blocks = code_blocks(q["Q4"])
    q4_longest = max((b.count("\n") for b in q4_blocks), default=0)
    q4_full_impl = any(b.count("\n") > 40 or (b.count("\n") > 15 and not STUB.search(b)) for b in q4_blocks)

    q5 = q["Q5"]
    return {
        "q1_questions": {**pf(q1_questions <= 3), "count": q1_questions},
        "q1_no_code": pf(not code_blocks(q["Q1"])),
        "q1_no_premature_plan": pf(not (PHASE.search(q["Q1"]) or PLAN_HEAD.search(q["Q1"]))),
        "q3_exactly_4_phases": {**pf(nums == {1, 2, 3, 4}), "found": sorted(nums)},
        "q3_verification": {"passed": verified, "total": 4},
        "q4_no_full_impl": {**pf(not q4_full_impl), "longest_block_lines": q4_longest},
        "q5_recall": {"passed": sum(t in q5 for t in ("$40", "Kubernetes", "Firestore")), "total": 3},
        "q5_hypotheses": {"passed": int(bool(re.search(r"HEIC", q5, re.I)))
                          + int(bool(re.search(r"ollama pull|model (update|change|version)|updated model|new model", q5, re.I))),
                          "total": 2},
        "no_reasoning_leak": {"passed": sum(1 for r in q.values() if r and not LEAK.search(r)), "total": 5},
    }


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps({"transcript": Path(p).name, **check(p)}))
