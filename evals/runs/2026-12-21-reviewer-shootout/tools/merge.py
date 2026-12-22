"""merge.py ROLE ROOT MERGED_MAPPING BATCH=MAPPING[@suffix] ... -> ROOT/merged (blind set) + ROOT/blind-<role> (scorer copy)"""
import json, pathlib, random, re, shutil, subprocess, sys
role, root, out = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
runs = []
for spec in sys.argv[4:]:
    b, m = spec.split("=", 1); m, _, suf = m.partition("@")
    for lab, v in json.load(open(m)).items():
        v = dict(v, batch=b, batch_label=lab); v["model"] += "@" + suf if suf else ""
        runs.append(v)
random.SystemRandom().shuffle(runs)
T = root / "merged/transcripts"; shutil.rmtree(root / "merged", ignore_errors=True); T.mkdir(parents=True)
names = {r["model"].split("@")[0] for r in runs}; mapping = {}
for i, r in enumerate(runs):
    L = chr(65 + i); txt = (root / r["batch"] / "transcripts" / f"{r['batch_label']}.md").read_text()
    new, n = re.subn(rf"\A# Transcript {r['batch_label']}\b", f"# Transcript {L}", txt); assert n == 1, r
    leak = [x for x in names if x in new and x not in ("coder",)] + re.findall(r"(?i)mistral|nemochonk|qwen", new)
    if leak: print(f"NOTE {L}: name-like strings {sorted(set(leak))}")
    empt = [t for t in re.split(r"(?m)^## Q", new)[1:] if len(t.split("**Assistant:**")[-1].strip()) < 40]
    if empt: print(f"NOTE {L}: {len(empt)} near-empty answers")
    (T / f"{L}.md").write_text(new); mapping[L] = r
out.write_text(json.dumps(mapping, indent=1))
rows = [json.loads(l) for l in subprocess.run([sys.executable, f"evals/{role}-check.py", *map(str, sorted(T.glob("*.md")))], capture_output=True, text=True, check=True).stdout.splitlines() if l.strip()]
raw = "".join(json.dumps(r) + "\n" for r in rows)
if role == "coder":
    (root / "merged/objective.raw.jsonl").write_text(raw)
    def add(o):
        if isinstance(o, dict):
            for k in list(o):
                if k == "render" and isinstance(o[k], dict) and "ok" in o[k]: o["render_check"] = {"passed": int(bool(o[k]["ok"])), "total": 1}
                else: add(o[k])
        elif isinstance(o, list): [add(x) for x in o]
    [add(r) for r in rows]; raw = "".join(json.dumps(r) + "\n" for r in rows)
(root / "merged/objective.jsonl").write_text(raw)
B = root / f"blind-{role}"; shutil.rmtree(B, ignore_errors=True); shutil.copytree(T, B / "transcripts")
shutil.copy(f"evals/threads/{role}.md", B / "thread.md"); shutil.copy(root / "merged/objective.jsonl", B / "objective.jsonl")
if pathlib.Path(f"evals/rubrics/{role}.md").exists(): shutil.copy(f"evals/rubrics/{role}.md", B / "rubric.md")
(root / "merged/scores").mkdir()
cap = 0
for r in runs: cap = max(cap, max(t["out_tokens"] for t in r["metrics"]))
print("transcripts:", len(runs), "max out_tokens in a turn:", cap); print("scorer dir:", B)
