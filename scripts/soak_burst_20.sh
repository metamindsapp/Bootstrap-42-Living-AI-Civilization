#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/scripts/env.sh"
LCH="$ROOT/CIV-OS-v1.5-PAIRS/civ_os/os_launcher.py"
CAPS="$ROOT/CIV-OS-v1.5-PAIRS/logs/capsules.log.jsonl"
LOG="$ROOT/sessions/SOAK-BURST-20.log"

ok=0; degraded=0; probe_fail=0; total=20  # Short burst of 20

echo "=== Burst Test: ${total} Delegations ===" | tee "$LOG"
date -u | tee -a "$LOG"

for i in $(seq 1 $total); do
  # Probe CLI
  if ! "$ROOT/scripts/cc_cli_probe.sh" "ECHO-OK" >/dev/null 2>&1; then
    probe_fail=$((probe_fail+1))
  fi

  # Run the mission
  python3 "$LCH" --adapter bash --turns 2 \
    --user "Use the auditor sub-agent to verify this repo's status. Start with PASS or FAIL, cite one receipt (path/line/hash/log), include exactly one TODO:, end with Because:" \
    >/dev/null 2>&1 || true

  # Check degraded flag
  if tail -n 1 "$CAPS" | grep -q '"degraded":true'; then
    degraded=$((degraded+1))
    echo "[#$i] degraded" | tee -a "$LOG"
  else
    ok=$((ok+1))
    echo "[#$i] ok" | tee -a "$LOG"
  fi

  # Pacing
  sleep 0.5
  
  # Progress every 5
  if [ $((i % 5)) -eq 0 ]; then
    echo "Progress: $i/$total (ok=$ok degraded=$degraded probe_fail=$probe_fail)" | tee -a "$LOG"
  fi
done

echo "BURST COMPLETE: ok=$ok degraded=$degraded probe_fail=$probe_fail" | tee -a "$LOG"
echo "Success rate: $((ok * 100 / total))%" | tee -a "$LOG"