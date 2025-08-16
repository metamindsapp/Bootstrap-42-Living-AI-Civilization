#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG="$ROOT/sessions/SOAK-100-BASH.log"

while true; do
  clear
  echo "=== SOAK TEST LIVE STATUS ==="
  echo "Time: $(date -u +'%H:%M:%S UTC')"
  echo "----------------------------"
  
  if [ -f "$LOG" ]; then
    # Get stats
    OK=$(grep "^\[#[0-9]*\] ok" "$LOG" | wc -l)
    DEGRADED=$(grep "^\[#[0-9]*\] degraded" "$LOG" | wc -l)
    TOTAL=$((OK + DEGRADED))
    
    # Show progress
    PROGRESS=$(grep "Progress:" "$LOG" | tail -1)
    echo "$PROGRESS"
    echo ""
    
    # Show stats
    if [ $TOTAL -gt 0 ]; then
      RATE=$((OK * 100 / TOTAL))
      echo "Stats: OK=$OK DEGRADED=$DEGRADED SUCCESS=${RATE}%"
    fi
    
    echo ""
    echo "Recent activity:"
    tail -8 "$LOG"
  else
    echo "Log file not found: $LOG"
  fi
  
  echo ""
  echo "Press Ctrl+C to stop"
  sleep 2
done