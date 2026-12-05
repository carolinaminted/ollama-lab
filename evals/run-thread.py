#!/usr/bin/env python3
"""Run a frozen eval thread against one or more Ollama models, blind-labeled.

Usage:
  run-thread.py [--think low|true|false] THREAD.md OUTDIR MAPPING.json model[:runs] [...]

Each (model, run) becomes one continuous multi-turn session via /api/chat.
Sessions are shuffled and labeled A, B, C... Transcripts go to OUTDIR/<label>.md
with no model name inside. The label->model mapping goes to MAPPING.json, which
should live somewhere the scorer does not read.

Every call is also appended to the usage log (~/.ollama-usage.jsonl, or $OLLAMA_USAGE_LOG),
which the Lights Out Brain reads: Ollama's MLX runner logs no token counts of its own.
"""
import base64, datetime, json, os, random, re, sys, time, urllib.request, uuid
from pathlib import Path

API = "http://localhost:11434/api/chat"
USAGE_LOG = Path(os.environ.get("OLLAMA_USAGE_LOG") or Path.home() / ".ollama-usage.jsonl")
_fingerprints = {}


def fingerprint(model):
    # Read at call time: a role name can later point at other weights, so the Brain files the call by these, not the name.
    if model not in _fingerprints:
        req = urllib.request.Request(API.replace("/api/chat", "/api/show"), json.dumps({"model": model}).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            shown = json.load(r)
        details, info = shown.get("details") or {}, shown.get("model_info") or {}
        _fingerprints[model] = {
            "format": details.get("format", ""),
            "architecture": info.get("general.architecture") or details.get("family", ""),
            "parameter_count": info.get("general.parameter_count", 0),
            "parameter_size": details.get("parameter_size", ""),
            "quantization": details.get("quantization_level", ""),
        }
    return _fingerprints[model]


def record_usage(model, response, source):
    entry = {"id": str(uuid.uuid4()), "at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "model": model,
             **fingerprint(model), "input_tokens": response.get("prompt_eval_count", 0),
             "output_tokens": response.get("eval_count", 0), "source": source}
    with USAGE_LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def parse_thread(path):
    text = Path(path).read_text()
    prompts = []
    # Optional "images: a.png, b.png" line between heading and fence; paths are relative to the thread file.
    for m in re.finditer(r"^## (Q\d+)[^\n]*\n+(?:images: ([^\n]+)\n+)?```\n(.*?)\n```", text, re.S | re.M):
        imgs = [(Path(path).parent / i.strip()).resolve() for i in m.group(2).split(",")] if m.group(2) else []
        prompts.append((m.group(1), m.group(3).strip(), imgs))
    if not prompts:
        sys.exit("no ## Qn fenced prompts found")
    return prompts


THINK = None  # None = model default; "low"/"medium"/"high" or False via --think


def chat(model, messages):
    payload = {"model": model, "messages": messages, "stream": False}
    if THINK is not None:
        payload["think"] = THINK
    t0 = time.time()
    try:
        req = urllib.request.Request(API, json.dumps(payload).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=1800) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        if THINK not in (None, False) and e.code == 400:  # model takes only a boolean think
            payload["think"] = False
            req = urllib.request.Request(API, json.dumps(payload).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=1800) as r:
                d = json.load(r)
        else:
            raise
    wall = time.time() - t0
    record_usage(model, d, "run-thread")
    toks = d.get("eval_count", 0)
    ed = d.get("eval_duration", 0) / 1e9
    return d["message"]["content"], {
        "wall_s": round(wall, 2),
        "prompt_tokens": d.get("prompt_eval_count", 0),
        "out_tokens": toks,
        "tok_per_s": round(toks / ed, 1) if ed else None,
        "prompt_eval_s": round(d.get("prompt_eval_duration", 0) / 1e9, 2),
        "load_s": round(d.get("load_duration", 0) / 1e9, 2),
    }


def main():
    global THINK
    args = sys.argv[1:]
    if "--think" in args:
        i = args.index("--think"); v = args[i + 1]; del args[i:i + 2]
        THINK = False if v.lower() in ("false", "off", "0") else True if v.lower() in ("true", "on") else v.lower()
    thread, outdir, mapping_path, *specs = args
    prompts = parse_thread(thread)
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)

    sessions = []
    for s in specs:
        model, _, runs = s.partition(":")
        for i in range(int(runs or 1)):
            sessions.append((model, i + 1))
    random.shuffle(sessions)
    labels = [chr(ord("A") + i) for i in range(len(sessions))]
    mapping = {}

    for label, (model, run) in zip(labels, sessions):
        print(f"[{label}] {model} run {run}", file=sys.stderr)
        messages, lines, metrics = [], [f"# Transcript {label}\n"], []
        for qid, prompt, imgs in prompts:
            msg = {"role": "user", "content": prompt}
            if imgs:
                msg["images"] = [base64.b64encode(i.read_bytes()).decode() for i in imgs]
                lines += [f"## {qid}\n", "**Images:** " + ", ".join(i.name for i in imgs) + "\n"]
            else:
                lines.append(f"## {qid}\n")
            messages.append(msg)
            reply, m = chat(model, messages)
            messages.append({"role": "assistant", "content": reply})
            metrics.append({"turn": qid, **m})
            lines += ["**User:**\n", "```", prompt, "```\n", "**Assistant:**\n", reply.strip(), "\n"]
            print(f"    {qid}: {m['out_tokens']} tok, {m['tok_per_s']} tok/s, {m['wall_s']}s", file=sys.stderr)
        (out / f"{label}.md").write_text("\n".join(lines))
        mapping[label] = {"model": model, "run": run, "metrics": metrics}

    Path(mapping_path).write_text(json.dumps(mapping, indent=2))
    print(f"wrote {len(sessions)} transcripts to {out}; mapping in {mapping_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
