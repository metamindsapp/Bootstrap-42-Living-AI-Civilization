#!/usr/bin/env bash
# adapters/bash_claude.sh — Claude Code CLI adapter v3
set -euo pipefail

# --- model/bin/env ------------------------------------------------------------
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
MODEL="${CLAUDE_MODEL:-sonnet}"

# Normalize some common aliases that cause 404s
case "$MODEL" in
  sonnet-4|sonnet-v4|claude-3.7-sonnet|claude-3-sonnet) MODEL="sonnet";;
esac

TO="${CLAUDE_TIMEOUT_S:-90}"
MAX_TURNS="${MAX_TURNS:-3}"
EXTRA="${CLAUDE_EXTRA_ARGS:-}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOGDIR="$ROOT/logs/adapter"
mkdir -p "$LOGDIR"
LOG="$LOGDIR/$(date -u +'%Y%m%dT%H%M%SZ')-call.log"

# Read prompt from stdin to TMP
TMP="$(mktemp)"; trap 'rm -f "$TMP"' EXIT
cat > "$TMP"
PROMPT="$(cat "$TMP")"

# Verify binary in PATH
if ! command -v "$CLAUDE_BIN" >/dev/null 2>&1; then
  echo "::ERROR:: claude binary not found in PATH" >&2
  exit 127
fi

# One-time model sanity ping (fast, don't block real call if it fails)
# If it throws a 'not_found_error', switch to 'sonnet' and log it.
if OUT="$("$CLAUDE_BIN" -p "PING" --model "$MODEL" --output-format text --max-turns 1 --dangerously-skip-permissions 2>&1)"; then
  :
else
  if echo "$OUT" | grep -q '"not_found_error"'; then
    echo "::WARN:: model '$MODEL' invalid; falling back to 'sonnet'" >&2
    MODEL="sonnet"
  fi
fi

# 2) Build invoke in print mode (-p) with safe flags
INVOKE=( "$CLAUDE_BIN" -p --model "$MODEL" \
         --output-format text --max-turns "$MAX_TURNS" \
         --dangerously-skip-permissions )

# 3) Prefer timeout if available
if command -v timeout >/dev/null 2>&1; then
  RUN=( timeout "${TO}s" "${INVOKE[@]}" )
else
  RUN=( "${INVOKE[@]}" )
fi

{
  echo "=== CLAUDE CALL ==="
  echo "utc: $(date -u +'%Y-%m-%dT%H:%M:%SZ')"
  echo "bin: $CLAUDE_BIN"
  echo "model: $MODEL"
  echo "timeout_s: $TO"
  echo "max_turns: $MAX_TURNS"
  echo "extra: $EXTRA"
  echo "prompt_len: ${#PROMPT}"
  echo "invoke: ${RUN[*]} \"<PROMPT>\""
} >>"$LOG"

# 4) Call with proper error handling
set -o pipefail
STDERR_TMP="$(mktemp)"; trap 'rm -f "$STDERR_TMP"' RETURN
OUT=$("${RUN[@]}" $EXTRA "$PROMPT" 2> >(tee "$STDERR_TMP" >>"$LOG" >&2))
rc=$?

# Treat API errors as failure even if rc==0
if [ $rc -ne 0 ] || echo "$OUT" | grep -qi 'API Error'; then
  echo "::ERROR:: cli_call_failed rc=$rc" >&2
  echo "rc: $rc" >>"$LOG"
  echo "output: $OUT" >>"$LOG"
  exit 1
fi

# Check for empty output
if [ -z "${OUT// }" ]; then
  echo "::ERROR:: empty_output rc=$rc" >&2
  echo "rc: $rc (empty)" >>"$LOG"
  exit 125
fi

# 6) Success
printf "%s\n" "$OUT"
echo "rc: 0" >>"$LOG"
echo "stdout_bytes: ${#OUT}" >>"$LOG"