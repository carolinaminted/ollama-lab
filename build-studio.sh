#!/usr/bin/env bash
# Build <role>-studio tags for the Mac Studio (M1 Max, 32 GB).
#
# Each tag is the promoted modelfiles/<role>/Modelfile (or the file named in ROLES) with only num_ctx
# lowered so the model stays fully on the GPU. The promoted Modelfiles are never modified.
#
# Usage:
#   ./build-studio.sh              # build all roles below
#   ./build-studio.sh coder ...    # build only the named roles
#   ./build-studio.sh --check      # also load each base once and report % GPU
#
# Run it again whenever a promoted Modelfile changes.
set -euo pipefail
cd "$(dirname "$0")"

# role:num_ctx. architect-high-fast, architect-high-slow and vision-fast (qwen4:35b-a3b-nvfp4, 35 GB,
# since 2026-12-04) don't fit on this machine. architect-low-fast moved to qwen4 on 2026-12-21, so its Studio
# tag names the earlier gemma4:26b Modelfile as a third field.
ROLES=(
  spark-fast:32768
  spark-chat:32768
  coder:16384
  vision-pro:16384
  architect-low-fast:16384:modelfiles/architect/Modelfile.gemma26b
)

CHECK=0
WANT=()
for arg in "$@"; do
  case "$arg" in
    --check) CHECK=1 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) WANT+=("$arg") ;;
  esac
done

mem_gib=$(( $(sysctl -n hw.memsize) / 1073741824 ))
if (( mem_gib > 48 )); then
  echo "This Mac has ${mem_gib} GB of RAM. Studio tags are for the 32 GB Mac Studio;" >&2
  echo "on the MacBook Pro, build the promoted Modelfiles directly." >&2
  exit 1
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

built=()
failed=0
for entry in "${ROLES[@]}"; do
  role=${entry%%:*}
  rest=${entry#*:}
  ctx=${rest%%:*}
  if (( ${#WANT[@]} )) && [[ ! " ${WANT[*]} " =~ " ${role} " ]]; then
    continue
  fi
  src=modelfiles/$role/Modelfile
  [[ $rest == *:* ]] && src=${rest#*:}
  if [[ ! -f $src ]]; then
    echo "skip  $role: $src not found" >&2
    failed=1
    continue
  fi
  if grep -q '^PARAMETER num_ctx' "$src"; then
    sed -E "s/^PARAMETER num_ctx .*/PARAMETER num_ctx $ctx/" "$src" > "$tmp/$role"
  else
    { cat "$src"; echo "PARAMETER num_ctx $ctx"; } > "$tmp/$role"
  fi
  printf '%-28s ctx %-6s ' "$role-studio" "$ctx"
  if ollama create "$role-studio" -f "$tmp/$role" > "$tmp/$role.log" 2>&1; then
    echo built
    built+=("$role-studio")
  else
    echo FAILED
    tail -3 "$tmp/$role.log" >&2
    failed=1
  fi
done

if (( CHECK )) && (( ${#built[@]} )); then
  echo
  echo "GPU fit (one load per base):"
  seen=" "
  for tag in "${built[@]}"; do
    base=$(ollama show --modelfile "$tag" | awk '/^FROM /{print $2; exit}')
    ctx=$(ollama show --modelfile "$tag" | awk '/^PARAMETER num_ctx /{print $3; exit}')
    key="$base@$ctx"
    [[ $seen == *" $key "* ]] && continue
    seen+="$key "
    curl -s localhost:11434/api/generate \
      -d "{\"model\":\"$tag\",\"prompt\":\"Say OK.\",\"stream\":false,\"think\":false,\"options\":{\"num_predict\":5}}" > /dev/null
    curl -s localhost:11434/api/ps | TAG="$tag" python3 -c '
import json, os, sys
for m in json.load(sys.stdin)["models"]:
    tag = os.environ["TAG"]
    if m["name"].split(":")[0] == tag:
        size = m["size"] / 1e9
        pct = 100 * m["size_vram"] / m["size"]
        warn = "" if pct >= 99.5 else "  <- spills to CPU, lower num_ctx"
        print(f"  {tag:<28} {size:5.1f} GB  GPU {pct:3.0f}%{warn}")'
    ollama stop "$tag" > /dev/null 2>&1 || true
  done
fi

exit $failed
