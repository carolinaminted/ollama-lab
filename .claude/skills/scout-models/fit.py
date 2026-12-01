#!/usr/bin/env python3
"""Estimate whether a model fits the GPU working set at a given context length.

Usage:
  fit.py TAG [--ctx N]                         installed model: reads /api/show + /api/tags
  fit.py --weights-gb W --layers L --kv-heads H --head-dim D [--ctx N]
                                               pre-pull: values from a Hugging Face config.json

KV estimate is f16 over all attention layers, an upper bound for hybrid Mamba models.
See reference/hardware-envelope.md.
"""
import argparse, json, subprocess, urllib.request

API = "http://localhost:11434"
OVERHEAD_GB = 2.0


def api(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def sysctl(name):
    try:
        return int(subprocess.run(["sysctl", "-n", name], capture_output=True, text=True).stdout.strip() or 0)
    except ValueError:
        return 0


def gpu_limit_gb():
    # decimal GB throughout, to match the sizes Ollama reports
    wired = sysctl("iogpu.wired_limit_mb")
    mem = sysctl("hw.memsize")
    if wired:
        return wired * 2**20 / 1e9, f"iogpu.wired_limit_mb={wired}"
    return mem * 0.75 / 1e9, f"default ~75% of {mem / 2**30:.0f} GiB RAM; iogpu.wired_limit_mb unset"


def from_installed(tag):
    show = api("/api/show", {"model": tag})
    info = show.get("model_info", {})
    arch = info.get("general.architecture", "")
    get = lambda k: info.get(f"{arch}.{k}")
    layers = get("block_count")
    kv_heads = get("attention.head_count_kv")
    if isinstance(kv_heads, list):  # per-layer list on some archs; zeros mark non-attention layers
        layers, kv_heads = sum(1 for h in kv_heads if h), max(kv_heads)
    key_len = get("attention.key_length")
    val_len = get("attention.value_length")
    if not key_len and get("embedding_length") and get("attention.head_count"):
        key_len = val_len = get("embedding_length") // get("attention.head_count")
    name = tag if ":" in tag else f"{tag}:latest"
    entry = next((m for m in api("/api/tags")["models"] if m["name"] == name), None)
    weights = entry["size"] / 1e9 if entry else None
    return weights, layers, kv_heads, key_len, val_len or key_len, arch


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tag", nargs="?")
    ap.add_argument("--ctx", type=int, default=32768)
    ap.add_argument("--weights-gb", type=float)
    ap.add_argument("--layers", type=int)
    ap.add_argument("--kv-heads", type=int)
    ap.add_argument("--head-dim", type=int)
    a = ap.parse_args()

    if a.tag:
        weights, layers, kv_heads, key_len, val_len, arch = from_installed(a.tag)
    else:
        if None in (a.weights_gb, a.layers, a.kv_heads, a.head_dim):
            ap.error("pre-pull mode needs --weights-gb --layers --kv-heads --head-dim")
        weights, layers, kv_heads, key_len, val_len, arch = a.weights_gb, a.layers, a.kv_heads, a.head_dim, a.head_dim, "?"

    limit, limit_src = gpu_limit_gb()
    print(f"model: {a.tag or 'pre-pull estimate'} (arch {arch or '?'})  ctx: {a.ctx}")
    print(f"GPU working-set limit: {limit:.1f} GB ({limit_src})")
    if weights is None:
        print("weights: unknown (tag not installed)")
        return
    if not all((layers, kv_heads, key_len)):
        print(f"weights: {weights:.1f} GB; KV: unknown (model_info lacks attention shape; MLX builds often do). "
              f"Measure with /bench.")
        return
    kv = a.ctx * layers * kv_heads * (key_len + val_len) * 2 / 1e9
    need = weights + kv + OVERHEAD_GB
    verdict = "FITS" if need <= 0.9 * limit else "TIGHT" if need <= limit else "DOES NOT FIT"
    print(f"weights {weights:.1f} GB + KV {kv:.1f} GB ({layers} attn layers x {kv_heads} kv heads x "
          f"{key_len}+{val_len}) + overhead {OVERHEAD_GB:.0f} GB = {need:.1f} GB -> {verdict}")


if __name__ == "__main__":
    main()
