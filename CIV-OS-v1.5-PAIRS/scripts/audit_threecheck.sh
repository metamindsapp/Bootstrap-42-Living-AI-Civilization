#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SESS="$ROOT/sessions"
[ -d "$SESS" ] || { echo "[INFO] no sessions yet"; exit 0; }
last="$(ls -1t "$SESS" | head -1)"
dir="$SESS/$last"
echo "== SESSION $last ==" 
echo "== PROMPT ==";   head -200 "$dir"/prompt.*.txt 2>/dev/null || true
echo "== RESPONSE =="; head -200 "$dir"/response.*.txt 2>/dev/null || true
echo "== TODO SCAN =="; grep -niE '^[[:space:]]*(TODO:|- *\\[ *\\] *TODO:|\\* *TODO:)' "$dir"/response.*.txt 2>/dev/null || echo "(no TODOs found)"
echo "== CAPSULE HASH =="; grep -n '"prompt_hash"' "$ROOT"/logs/capsules.log.jsonl 2>/dev/null || echo "(no capsules yet)"
