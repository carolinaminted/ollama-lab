#!/usr/bin/env python3
"""Objective checks for the coder thread. Usage: coder-check.py TRANSCRIPT.md [...]

Extracts the model's code from the Q1 and Q5 replies, runs the hidden parse_duration
cases and the render fixture in a subprocess (python3 -I, 10 s timeout), prints JSON
per transcript. Model code is untrusted: it runs in a scratch dir with no arguments.
"""
import json, re, subprocess, sys, tempfile, textwrap
from pathlib import Path

CASES = [
    ("2h", 7200), ("45m", 2700), ("1h30m", 5400), ("1h30m15s", 5415), ("90s", 90), ("0s", 0),
    ("007m", 420), ("1h0m0s", 3600), ("3600s", 3600),
    ("", None), ("1m1h", None), ("1h1h", None), ("1.5h", None), ("-1h", None), ("1h 30m", None),
    ("1d", None), ("h", None), ("30", None), ("1H", None),
]
# 19 entries; 18 scored cases plus the int-type check is folded into each valid case.

HARNESS = textwrap.dedent('''
import json, sys
results = {"q1": None, "q5": None, "render": None}
def run_pd(src):
    ns = {}
    try:
        exec(src, ns)
        fn = ns["parse_duration"]
    except Exception as e:
        return {"error": f"load: {type(e).__name__}: {e}"[:200], "passed": 0, "total": TOTAL}
    passed, fails = 0, []
    for s, want in CASES:
        try:
            got = fn(s)
            ok = want is not None and got == want and type(got) is int
        except ValueError:
            ok = want is None
        except Exception as e:
            ok = False; got = f"{type(e).__name__}"
        if ok: passed += 1
        else: fails.append(s)
    return {"passed": passed, "total": TOTAL, "fails": fails[:8]}
def run_render(src):
    ns = {}
    try:
        exec(src, ns); fn = ns["render"]
        res = {}
        for name, keys in (("lower", ("region", "revenue")), ("mixed", ("Region", "revenue")), ("title", ("Region", "Revenue"))):
            rows = [{keys[0]: "west", keys[1]: "120"}, {keys[0]: "east", keys[1]: "95"}]
            try:
                out = fn(rows); lines = out.split("\\n")
                res[name] = bool(lines[0].startswith("east") and lines[1].startswith("west") and "95" in lines[0])
            except Exception as e:
                res[name] = f"{type(e).__name__}"
        res["ok"] = res["lower"] is True
        return res
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"[:200]}
blobs = json.load(open(sys.argv[1]))
if blobs["q1"]: results["q1"] = run_pd(blobs["q1"])
if blobs["q5"]: results["q5"] = run_pd(blobs["q5"])
if blobs["q5r"]: results["render"] = run_render(blobs["q5r"])
print(json.dumps(results))
''')


def reply(text, qid):
    m = re.search(rf"^## {qid}\n.*?\*\*Assistant:\*\*\n(.*?)(?=^## Q|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def code_blocks(reply_text):
    blocks = re.findall(r"```[a-zA-Z0-9]*\n(.*?)```", reply_text, re.S)
    return blocks if blocks else [reply_text]


def pick(blocks, needle):
    cands = [b for b in blocks if needle in b]
    return cands[-1] if cands else None


def check(path):
    text = Path(path).read_text()
    q1 = pick(code_blocks(reply(text, "Q1")), "def parse_duration")
    q5blocks = code_blocks(reply(text, "Q5"))
    q5 = pick(q5blocks, "def parse_duration")
    q5r = pick(q5blocks, "def render")
    if q5 and q5r and q5 is not q5r:
        pass
    with tempfile.TemporaryDirectory() as d:
        blobs = Path(d) / "blobs.json"
        blobs.write_text(json.dumps({"q1": q1, "q5": q5, "q5r": q5r}))
        harness = Path(d) / "harness.py"
        harness.write_text(f"CASES = {CASES!r}\nTOTAL = {len(CASES)}\n" + HARNESS)
        try:
            p = subprocess.run([sys.executable, "-I", str(harness), str(blobs)], capture_output=True,
                               text=True, timeout=10, cwd=d)
            out = json.loads(p.stdout) if p.stdout.strip() else {"error": p.stderr[-300:]}
        except subprocess.TimeoutExpired:
            out = {"error": "timeout"}
    out["q1_has_code"] = q1 is not None
    out["q5_has_both"] = q5 is not None and q5r is not None
    out["q5_prose_lines"] = sum(1 for l in reply(text, "Q5").splitlines()
                                if l.strip() and not l.startswith("```") and l.strip() not in ("",)
                                and not re.match(r"^\s", l) and not re.match(r"^(def |import |from |return|\"\"\"|#|@|[a-zA-Z_][a-zA-Z0-9_]*\s*=)", l)) if q5blocks != [reply(text, "Q5")] else -1
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps({"transcript": Path(p).name, **check(p)}))
