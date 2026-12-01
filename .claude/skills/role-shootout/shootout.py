#!/usr/bin/env python3
"""Role shootout: generate, build and rank one system prompt across many base models.

Usage:
  shootout.py gen ROLE ALIAS=BASE_TAG [...] [--params-from MODELFILE]
      Writes modelfiles/ROLE/Modelfile.ALIAS (SYSTEM.txt + params) and Modelfile.ALIAS-noprompt
      (params only). Params come from modelfiles/ROLE/PARAMS.txt or --params-from. Never overwrites.
  shootout.py build ROLE [ALIAS ...] [--dry-run]
      ollama create ROLE-ALIAS[-noprompt] for each Modelfile.ALIAS* (default: all but BUILT-*).
  shootout.py leaderboard --batch MAPPING.json:BATCH_DIR [...] [--sort objective|rubric] [--json OUT]
      BATCH_DIR holds scores/*.json (blind-scorer output) and/or objective.jsonl (role checker
      output, one {"transcript": "A.md", ...} per line). Ranks models, with prompt lift vs -noprompt.
"""
import argparse, json, subprocess, sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[3]
MODELFILES = ROOT / "modelfiles"


def param_lines(path):
    return [l.rstrip() for l in Path(path).read_text().splitlines() if l.startswith("PARAMETER ")]


def cmd_gen(a):
    role_dir = MODELFILES / a.role
    system = (role_dir / "SYSTEM.txt").read_text().strip()
    if '"""' in system:
        sys.exit("SYSTEM.txt contains triple quotes; Modelfile SYSTEM blocks cannot hold them")
    params = param_lines(a.params_from) if a.params_from else param_lines(role_dir / "PARAMS.txt")
    if not params:
        sys.exit("no PARAMETER lines found (PARAMS.txt or --params-from)")
    for spec in a.pairs:
        alias, _, base = spec.partition("=")
        if not base:
            sys.exit(f"expected ALIAS=BASE_TAG, got {spec}")
        files = {
            role_dir / f"Modelfile.{alias}": f'FROM {base}\n\nSYSTEM """\n{system}\n"""\n\n' + "\n".join(params) + "\n",
            role_dir / f"Modelfile.{alias}-noprompt": f"FROM {base}\n\n" + "\n".join(params) + "\n",
        }
        for path, text in files.items():
            if path.exists():
                print(f"skip {path.relative_to(ROOT)} (exists)")
                continue
            path.write_text(text)
            print(f"wrote {path.relative_to(ROOT)}")


def cmd_build(a):
    role_dir = MODELFILES / a.role
    files = sorted(p for p in role_dir.glob("Modelfile.*") if not p.name.startswith("Modelfile.BUILT-"))
    if a.aliases:
        files = [p for p in files if p.name.split(".", 1)[1].removesuffix("-noprompt") in a.aliases]
    for p in files:
        tag = f"{a.role}-{p.name.split('.', 1)[1]}"
        cmd = ["ollama", "create", tag, "-f", str(p)]
        print(" ".join(cmd))
        if not a.dry_run:
            subprocess.run(cmd, check=True)


def objective_fraction(d):
    """Sum every nested {passed, total} pair; checkers report per-part results this way."""
    passed = total = 0
    stack = [d]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            if isinstance(x.get("passed"), int) and isinstance(x.get("total"), int):
                passed += x["passed"]
                total += x["total"]
            else:
                stack.extend(x.values())
    return passed / total if total else None


def load_batch(spec):
    mapping_path, _, batch_dir = spec.partition(":")
    mapping = json.loads(Path(mapping_path).read_text())
    batch = Path(batch_dir)
    runs = {label: {"model": m["model"], "metrics": m.get("metrics", []), "dims": {}, "objective": None}
            for label, m in mapping.items()}
    scorers = [json.loads(p.read_text()) for p in sorted((batch / "scores").glob("*.json"))]
    for label, r in runs.items():
        per_scorer = []
        for sc in scorers:
            dims = {}
            for s in sc["scores"]:
                if s["label"] == label:
                    dims[s["dimension"]] = dims.get(s["dimension"], 0) + s["score"]
            if dims:
                per_scorer.append(dims)
        if per_scorer:
            r["dims"] = {d: mean(ps[d] for ps in per_scorer) for d in per_scorer[0]}
    obj = batch / "objective.jsonl"
    if obj.exists():
        for line in obj.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                label = Path(rec["transcript"]).stem
                if label in runs:
                    frac = objective_fraction(rec)
                    runs[label]["objective"] = 0.0 if frac is None else frac
    return list(runs.values())


def aggregate(runs):
    by_model = {}
    for r in runs:
        by_model.setdefault(r["model"].removesuffix(":latest"), []).append(r)
    rows = {}
    for model, rs in by_model.items():
        totals = [sum(r["dims"].values()) for r in rs if r["dims"]]
        objs = [r["objective"] for r in rs if r["objective"] is not None]
        tps = [m["tok_per_s"] for r in rs for m in r["metrics"] if m.get("tok_per_s")]
        walls = [sum(m.get("wall_s", 0) for m in r["metrics"]) for r in rs if r["metrics"]]
        dims = sorted({d for r in rs for d in r["dims"]})
        rows[model] = {
            "n": len(rs),
            "rubric": round(mean(totals), 2) if totals else None,
            "dims": {d: round(mean(r["dims"][d] for r in rs if d in r["dims"]), 2) for d in dims},
            "objective": round(100 * mean(objs), 1) if objs else None,
            "tok_s": round(mean(tps), 1) if tps else None,
            "wall_s": round(mean(walls), 1) if walls else None,
        }
    for model, row in rows.items():
        bare = rows.get(f"{model}-noprompt")
        if bare:
            row["lift_rubric"] = None if None in (row["rubric"], bare["rubric"]) else round(row["rubric"] - bare["rubric"], 2)
            row["lift_objective"] = None if None in (row["objective"], bare["objective"]) else round(row["objective"] - bare["objective"], 1)
    return rows


def fmt(x, signed=False):
    if x is None:
        return "—"
    return f"{x:+g}" if signed else f"{x:g}"


def cmd_leaderboard(a):
    runs = [r for spec in a.batch for r in load_batch(spec)]
    rows = aggregate(runs)
    has_obj = any(r["objective"] is not None for r in rows.values())
    key = a.sort or ("objective" if has_obj else "rubric")
    order = sorted(rows, key=lambda m: (rows[m][key] is not None, rows[m][key] or 0, rows[m]["rubric"] or 0), reverse=True)
    dims = sorted({d for r in rows.values() for d in r["dims"]})
    print(f"Sorted by {key}. Rubric = mean thread total across scorers and runs; objective = % hidden checks passed.\n")
    print("| # | Model | n | Objective % | Rubric | " + " | ".join(dims) + " | Lift (obj / rubric) vs -noprompt | tok/s | wall s |")
    print("|" + "---|" * (len(dims) + 8))
    for i, m in enumerate(order, 1):
        r = rows[m]
        lift = f"{fmt(r.get('lift_objective'), True)} / {fmt(r.get('lift_rubric'), True)}" if "lift_rubric" in r else ""
        print(f"| {i} | {m} | {r['n']} | {fmt(r['objective'])} | {fmt(r['rubric'])} | "
              + " | ".join(fmt(r["dims"].get(d)) for d in dims) + f" | {lift} | {fmt(r['tok_s'])} | {fmt(r['wall_s'])} |")
    if a.json:
        Path(a.json).write_text(json.dumps({"sorted_by": key, "order": order, "rows": rows}, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen")
    g.add_argument("role")
    g.add_argument("pairs", nargs="+")
    g.add_argument("--params-from")
    b = sub.add_parser("build")
    b.add_argument("role")
    b.add_argument("aliases", nargs="*")
    b.add_argument("--dry-run", action="store_true")
    l = sub.add_parser("leaderboard")
    l.add_argument("--batch", action="append", required=True)
    l.add_argument("--sort", choices=["objective", "rubric"])
    l.add_argument("--json")
    a = ap.parse_args()
    {"gen": cmd_gen, "build": cmd_build, "leaderboard": cmd_leaderboard}[a.cmd](a)


if __name__ == "__main__":
    main()
