#!/usr/bin/env python3
"""Measure load time, prompt and generation speed, memory and GPU residency per model.

Usage:
  bench.py MODEL [MODEL ...] [--prompts benchmarks/prompts/speed-v1.md] [--think low|false]
           [--label NAME] [--force]

Models run one at a time: load, run every prompt, read /api/ps, unload. Aborts if another
model is loaded or an `ollama pull` is running, unless --force (results then marked
contaminated). Models loaded by someone else mid-run, and request errors such as a Metal OOM,
are recorded in the results rather than crashing the run. Writes benchmarks/results/<date>-<label>.md and a .json sidecar.
"""
import argparse, datetime, importlib.util, json, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
API = "http://localhost:11434"

# reuse the thread parser so prompt sets and eval threads share one format
_spec = importlib.util.spec_from_file_location("run_thread", ROOT / "evals/run-thread.py")
run_thread = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_thread)


def api(path, body=None, timeout=900):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def filler(n_words):
    lines, words, i = [], 0, 0
    while words < n_words:
        status = 500 if i % 37 == 11 else 200
        line = f"2026-11-01T12:{i // 60 % 60:02d}:{i % 60:02d} api-{i % 7} GET /v1/items/{i} status={status} latency={(i * 13) % 90 + 5}ms"
        lines.append(line)
        words += len(line.split())
        i += 1
    return "\n".join(lines)


def expand(prompt):
    return re.sub(r"\{\{filler:(\d+)\}\}", lambda m: filler(int(m.group(1))), prompt)


def others_loaded(models):
    return {m["name"] for m in api("/api/ps").get("models", []) if m["name"] not in models}


def contamination(models):
    reasons = []
    loaded = sorted(others_loaded(models))
    if loaded:
        reasons.append(f"other models loaded: {', '.join(loaded)}")
    pulls = subprocess.run(["pgrep", "-fl", "ollama pull"], capture_output=True, text=True).stdout.strip()
    if pulls:
        reasons.append("ollama pull running")
    return reasons


def chat(model, prompt, think):
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False,
               "keep_alive": "10m"}
    if think is not None:
        payload["think"] = think
    try:
        return api("/api/chat", payload)
    except urllib.error.HTTPError as e:
        if think not in (None, False) and e.code == 400:  # model takes only a boolean think
            payload["think"] = False
            return api("/api/chat", payload)
        raise


def bench_model(model, prompts, think, models):
    load = api("/api/generate", {"model": model, "prompt": "", "keep_alive": "10m"})
    turns, error, intruders = [], None, set()
    for qid, prompt, *_ in prompts:
        try:
            d = chat(model, expand(prompt), think)
            run_thread.record_usage(model, d, "bench")
        except urllib.error.HTTPError as e:
            error = f"{qid}: HTTP {e.code} {e.read().decode(errors='replace')[:300]}"
            intruders |= others_loaded(models)
            break
        intruders |= others_loaded(models)
        pe, pd = d.get("prompt_eval_count", 0), d.get("prompt_eval_duration", 0) / 1e9
        ec, ed = d.get("eval_count", 0), d.get("eval_duration", 0) / 1e9
        turns.append({
            "turn": qid, "prompt_tokens": pe, "prompt_tok_s": round(pe / pd, 1) if pd else None,
            "out_tokens": ec, "gen_tok_s": round(ec / ed, 1) if ed else None,
            "ttft_s": round((d.get("load_duration", 0) + d.get("prompt_eval_duration", 0)) / 1e9, 2),
            "thinking_chars": len(d["message"].get("thinking") or ""),
        })
    ps = next((m for m in api("/api/ps").get("models", []) if m["name"].split(":")[0] == model.split(":")[0]), {})
    api("/api/generate", {"model": model, "keep_alive": 0})
    size = ps.get("size", 0)
    gen = [t["gen_tok_s"] for t in turns if t["gen_tok_s"]]
    return {
        "model": model, "load_s": round(load.get("load_duration", 0) / 1e9, 2),
        "runner": ps.get("runner", ""), "quant": ps.get("details", {}).get("quantization_level", ""),
        "mem_gb": round(size / 1e9, 1), "gpu_pct": round(100 * ps.get("size_vram", 0) / size) if size else None,
        "ctx": ps.get("context_length"), "gen_tok_s": round(sum(gen) / len(gen), 1) if gen else None,
        "long_prompt_tok_s": max((t["prompt_tok_s"] or 0 for t in turns), default=None),
        "turns": turns, "error": error, "intruders": sorted(intruders),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("models", nargs="+")
    ap.add_argument("--prompts", default=str(ROOT / "benchmarks/prompts/speed-v1.md"))
    ap.add_argument("--think")
    ap.add_argument("--label", default="bench")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    think = {"false": False, "true": True}.get(a.think, a.think)

    reasons = contamination(a.models)
    if reasons and not a.force:
        sys.exit(f"machine not quiet: {'; '.join(reasons)}. Wait, or rerun with --force (marks results contaminated).")
    prompts = run_thread.parse_thread(a.prompts)
    version = api("/api/version")["version"]
    results = []
    for m in a.models:
        print(f"[{m}] loading…", file=sys.stderr)
        r = bench_model(m, prompts, think, a.models)
        print(f"    {r['gen_tok_s']} gen tok/s, {r['mem_gb']} GB, {r['gpu_pct']}% GPU, {r['runner']}"
              + (f" · ERROR {r['error']}" if r["error"] else ""), file=sys.stderr)
        if r["intruders"]:
            reasons.append(f"{m}: loaded alongside it mid-run: {', '.join(r['intruders'])}")
        results.append(r)

    date = datetime.date.today().isoformat()
    out = ROOT / "benchmarks/results" / f"{date}-{a.label}"
    lines = [f"# Bench — {a.label}, {date}", "",
             f"Prompt set: `{Path(a.prompts).relative_to(ROOT) if Path(a.prompts).is_relative_to(ROOT) else a.prompts}` · "
             f"Ollama {version} · think: {a.think or 'model default'} · one model resident at a time"]
    if reasons:
        lines.append(f"**Contaminated:** {'; '.join(reasons)}. Re-run on a quiet machine before trusting speed.")
    lines += ["", "| Model | Runner | Quant | Load s | Long-prompt tok/s | Gen tok/s | Mem GB | % GPU | Ctx | Thinking chars |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        think_chars = sum(t["thinking_chars"] for t in r["turns"])
        lines.append(f"| {r['model']} | {r['runner']} | {r['quant']} | {r['load_s']} | {r['long_prompt_tok_s']} | "
                     f"{r['gen_tok_s']} | {r['mem_gb']} | {r['gpu_pct']} | {r['ctx']} | {think_chars} |")
    lines += [f"\n**{r['model']} failed** at {r['error']}" for r in results if r["error"]]
    Path(f"{out}.md").write_text("\n".join(lines) + "\n")
    Path(f"{out}.json").write_text(json.dumps(
        {"date": date, "ollama": version, "think": a.think, "prompts": a.prompts,
         "contaminated": reasons, "results": results}, indent=2))
    print(f"wrote {out}.md", file=sys.stderr)


if __name__ == "__main__":
    main()
