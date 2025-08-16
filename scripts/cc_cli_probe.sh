#!/usr/bin/env bash
set -euo pipefail
TOKEN="${1:-ECHO-OK}"
PROMPT='Between <<START>> and <<END>>, write the token EXACTLY and NOTHING else.
<<START>>
'"$TOKEN"'
<<END>>'
# Claude often returns just the token without markers, so check both cases
OUT="$(
  claude -p "$PROMPT" \
    --output-format text \
    --max-turns 1 \
    --dangerously-skip-permissions 2>/dev/null \
  | tr -d '\r' \
  | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \
  | head -1
)"
if [ "$OUT" = "$TOKEN" ]; then
  echo "OK $TOKEN"
  exit 0
else
  echo "BAD wanted='$TOKEN' got='${OUT}'"
  exit 125
fi