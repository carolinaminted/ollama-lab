#!/usr/bin/env python3
"""Lab status: roles, builds, staleness, machine state, and disk that removal would actually free.

Usage:
  lab_status.py                          full status
  lab_status.py --machine                one line: loaded models, pull running, free disk (SessionStart hook)
  lab_status.py --prune ROLE [--keep TAG ...]
                                         list ROLE's builds that could go, with real reclaimable bytes
                                         (prints ollama rm commands; never runs them)

Builds share their base's weight blobs, so a tag's exclusive bytes (blobs no other tag
references) are what `ollama rm` frees, not its listed size.
"""
import argparse, datetime, json, shutil, subprocess, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "models"
MODELFILES = ROOT / "modelfiles"
API = "http://localhost:11434"
SYSTEM_MEDIA = "application/vnd.ollama.image.system"


def api(path):
    with urllib.request.urlopen(API + path, timeout=30) as r:
        return json.load(r)


def gb(n):
    return f"{n / 1e9:.1f}"


def blob_path(digest):
    return MODELS / "blobs" / digest.replace(":", "-")


def manifest_index():
    """{name:tag: (set of blob digests, has_system_layer)} across v1 and v2 manifest trees."""
    index = {}
    for tree in ("manifests", "manifests-v2"):
        for path in (MODELS / tree).glob("*/library/*/*"):
            if not path.is_file():
                continue
            try:
                d = json.loads(path.read_text())
            except (json.JSONDecodeError, OSError):
                continue
            layers, digests = list(d.get("layers", [])), set()
            if "config" in d:
                digests.add(d["config"]["digest"])
            for sub in d.get("manifests", []):  # v2 list: per-runner manifests stored as blobs
                digests.add(sub["digest"])
                bp = blob_path(sub["digest"])
                if bp.is_file():
                    inner = json.loads(bp.read_text())
                    layers += inner.get("layers", [])
                    if "config" in inner:
                        digests.add(inner["config"]["digest"])
            digests |= {l["digest"] for l in layers}
            name = f"{path.parent.name}:{path.name}"
            prev = index.get(name, (set(), False))
            index[name] = (prev[0] | digests, prev[1] or any(l.get("mediaType") == SYSTEM_MEDIA for l in layers))
    return index


def blob_sizes(digests):
    sizes = {}
    for d in digests:
        p = blob_path(d)
        sizes[d] = p.stat().st_size if p.is_file() else 0
    return sizes


def reclaimable(group, index, sizes):
    """Bytes freed if every tag in group were removed: blobs referenced only by tags in group."""
    group_blobs = set().union(*(index[t][0] for t in group if t in index)) if group else set()
    others = set().union(*(b for t, (b, _) in index.items() if t not in group)) if index else set()
    return sum(sizes.get(d, 0) for d in group_blobs - others)


def roles(tags):
    out = []
    for role_dir in sorted(p for p in MODELFILES.iterdir() if p.is_dir()):
        role = role_dir.name
        entries = []
        for mf in sorted(role_dir.glob("Modelfile*")):
            if mf.name.startswith("Modelfile.BUILT-"):
                continue
            suffix = mf.name.removeprefix("Modelfile").lstrip(".")
            tag = f"{role}-{suffix}:latest" if suffix else f"{role}:latest"
            t = tags.get(tag)
            stale = bool(t) and datetime.datetime.fromtimestamp(mf.stat().st_mtime, datetime.timezone.utc) \
                > datetime.datetime.fromisoformat(t["modified_at"])
            entries.append({"file": mf.name, "tag": tag, "built": bool(t), "stale": stale})
        out.append({"role": role, "promoted": (role_dir / "Modelfile").exists() and f"{role}:latest" in tags,
                    "entries": entries})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--machine", action="store_true")
    ap.add_argument("--prune")
    ap.add_argument("--keep", nargs="*", default=[])
    a = ap.parse_args()

    if a.machine:
        try:
            loaded = api("/api/ps").get("models", [])
        except OSError:
            print("Lab: Ollama server not running.")
            return
        pull = subprocess.run(["pgrep", "-fl", "ollama pull"], capture_output=True, text=True).stdout.strip()
        print(f"Lab: loaded {', '.join(f'{m['name']} ({gb(m['size'])} GB)' for m in loaded) or 'none'} · "
              f"pull running: {'yes' if pull else 'no'} · disk free {gb(shutil.disk_usage(MODELS).free)} GB · "
              f"{'quiet' if not loaded and not pull else 'NOT quiet: no /bench'}")
        return

    tags = {m["name"]: m for m in api("/api/tags")["models"]}
    index = {t: v for t, v in manifest_index().items() if t in tags}
    sizes = blob_sizes(set().union(*(b for b, _ in index.values())))
    role_info = roles(tags)

    if a.prune:
        r = next((x for x in role_info if x["role"] == a.prune), None)
        if not r:
            raise SystemExit(f"no modelfiles/{a.prune}/")
        keep = {k if ":" in k else f"{k}:latest" for k in a.keep} | {f"{a.prune}:latest"}
        cands = [e["tag"] for e in r["entries"] if e["built"] and e["tag"] not in keep]
        print(f"Prune candidates for {a.prune} (keeping {', '.join(sorted(keep))}):")
        for t in cands:
            print(f"  {t:45} listed {gb(tags[t]['size']):>6} GB   exclusive {gb(reclaimable([t], index, sizes)):>6} GB")
        print(f"Removing all {len(cands)} frees {gb(reclaimable(cands, index, sizes))} GB "
              f"(shared base weights stay while any other tag uses them).")
        if cands:
            print("\nCommands (confirm with the user first, one by one or as a batch):")
            print("\n".join(f"  ollama rm {t}" for t in cands))
        return

    loaded = api("/api/ps").get("models", [])
    pull = subprocess.run(["pgrep", "-fl", "ollama pull"], capture_output=True, text=True).stdout.strip()
    free = shutil.disk_usage(MODELS).free
    print("## Machine")
    print(f"Loaded: {', '.join(f'{m['name']} ({gb(m['size'])} GB, {round(100 * m['size_vram'] / m['size']) if m['size'] else 0}% GPU, {m.get('runner', '')})' for m in loaded) or 'none'}")
    print(f"Pull running: {'yes' if pull else 'no'} · Disk free: {gb(free)} GB · Blob store: {gb(sum(sizes.values()))} GB "
          f"across {len(tags)} tags (listed sizes sum to {gb(sum(t['size'] for t in tags.values()))} GB)")

    print("\n## Roles")
    print("| Role | Promoted | Builds | Not built | Stale (Modelfile newer than build) | Reclaimable if all non-promoted builds removed |")
    print("|---|---|---|---|---|---|")
    matched = set()
    for r in role_info:
        built = [e for e in r["entries"] if e["built"]]
        matched |= {e["tag"] for e in built}
        removable = [e["tag"] for e in built if e["tag"] != f"{r['role']}:latest"]
        print(f"| {r['role']} | {'yes' if r['promoted'] else 'no'} | {len(built)} | "
              f"{', '.join(e['file'] for e in r['entries'] if not e['built']) or '—'} | "
              f"{', '.join(e['tag'].removesuffix(':latest') for e in built if e['stale']) or '—'} | "
              f"{gb(reclaimable(removable, index, sizes))} GB |")

    bases = sorted(t for t, (_, has_sys) in index.items() if not has_sys and t not in matched)
    orphans = sorted(t for t in tags if t not in matched and t not in bases)
    print("\n## Bases (the only removals that free real space)")
    for t in bases:
        # MLX bases store weights as many small shards, so match dependents by shared bytes, not one big blob
        base_bytes = sum(sizes.get(d, 0) for d in index[t][0])
        deps = sorted(o for o, (b, _) in index.items()
                      if o != t and sum(sizes.get(d, 0) for d in b & index[t][0]) > base_bytes / 2)
        print(f"- {t}: {gb(tags[t]['size'])} GB listed; dropping it with its {len(deps)} dependent builds frees "
              f"{gb(reclaimable([t] + deps, index, sizes))} GB"
              + (f" ({', '.join(d.removesuffix(':latest') for d in deps)})" if deps else ""))
    print("\n## Builds with no matching Modelfile (tag ≠ <role>-<suffix>)")
    for t in orphans:
        print(f"- {t}: {gb(reclaimable([t], index, sizes))} GB exclusive")
    if not orphans:
        print("- none")


if __name__ == "__main__":
    main()
