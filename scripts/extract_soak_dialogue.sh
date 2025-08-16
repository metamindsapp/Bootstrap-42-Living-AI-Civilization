#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Output file for consolidated visibility
OUTPUT="$ROOT/sessions/SOAK-100-FULL-VISIBILITY.txt"

echo "=== SOAK TEST FULL VISIBILITY EXTRACTION ===" > "$OUTPUT"
echo "Timestamp: $(date -u)" >> "$OUTPUT"
echo "=" >> "$OUTPUT"
echo "" >> "$OUTPUT"

# 1. Main soak test log
echo "====== MAIN SOAK LOG ======" >> "$OUTPUT"
if [ -f "$ROOT/sessions/SOAK-100-BASH.log" ]; then
  cat "$ROOT/sessions/SOAK-100-BASH.log" >> "$OUTPUT"
fi
echo "" >> "$OUTPUT"

# 2. Capsules log (JSON lines with agent responses)
echo "====== CAPSULES LOG (RAW AGENT RESPONSES) ======" >> "$OUTPUT"
if [ -f "$ROOT/CIV-OS-v1.5-PAIRS/logs/capsules.log.jsonl" ]; then
  # Extract the last 100 entries matching our test timeframe
  tail -100 "$ROOT/CIV-OS-v1.5-PAIRS/logs/capsules.log.jsonl" >> "$OUTPUT"
fi
echo "" >> "$OUTPUT"

# 3. PAIRS log (conversation pairs)
echo "====== PAIRS LOG (CONVERSATION PAIRS) ======" >> "$OUTPUT"
if [ -f "$ROOT/CIV-OS-v1.5-PAIRS/logs/pairs.log.jsonl" ]; then
  tail -100 "$ROOT/CIV-OS-v1.5-PAIRS/logs/pairs.log.jsonl" >> "$OUTPUT"
fi
echo "" >> "$OUTPUT"

# 4. Extract prompts and responses from session directories
echo "====== SESSION DIALOGUES (PROMPTS & RESPONSES) ======" >> "$OUTPUT"

# Get the most recent session directories (last 10 for sample)
for session_dir in $(ls -dt "$ROOT/CIV-OS-v1.5-PAIRS/sessions"/*/ 2>/dev/null | head -10); do
  session_id=$(basename "$session_dir")
  echo "" >> "$OUTPUT"
  echo "--- Session: $session_id ---" >> "$OUTPUT"
  
  # Extract architect prompt/response if exists
  if [ -f "$session_dir/prompt.architect.v1.txt" ]; then
    echo "[ARCHITECT PROMPT]:" >> "$OUTPUT"
    head -50 "$session_dir/prompt.architect.v1.txt" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
  fi
  
  if [ -f "$session_dir/response.architect.v1.txt" ]; then
    echo "[ARCHITECT RESPONSE]:" >> "$OUTPUT"
    cat "$session_dir/response.architect.v1.txt" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
  fi
  
  # Extract auditor prompt/response if exists
  if [ -f "$session_dir/prompt.auditor.v1.txt" ]; then
    echo "[AUDITOR PROMPT]:" >> "$OUTPUT"
    head -50 "$session_dir/prompt.auditor.v1.txt" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
  fi
  
  if [ -f "$session_dir/response.auditor.v1.txt" ]; then
    echo "[AUDITOR RESPONSE]:" >> "$OUTPUT"
    cat "$session_dir/response.auditor.v1.txt" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
  fi
  
  # Extract TODOs if exists
  if [ -f "$session_dir/todos.auditor.v1.jsonl" ]; then
    echo "[AUDITOR TODOS]:" >> "$OUTPUT"
    cat "$session_dir/todos.auditor.v1.jsonl" >> "$OUTPUT"
    echo "" >> "$OUTPUT"
  fi
done

# 5. Recent adapter logs
echo "====== RECENT ADAPTER LOGS ======" >> "$OUTPUT"
for log in $(ls -t "$ROOT/CIV-OS-v1.5-PAIRS/logs/adapter"/*.log 2>/dev/null | head -5); do
  echo "--- $(basename "$log") ---" >> "$OUTPUT"
  cat "$log" >> "$OUTPUT"
  echo "" >> "$OUTPUT"
done

echo "" >> "$OUTPUT"
echo "=== END OF EXTRACTION ===" >> "$OUTPUT"
echo "Total size: $(wc -c < "$OUTPUT") bytes" >> "$OUTPUT"

echo "Extraction complete: $OUTPUT"
echo "Size: $(du -h "$OUTPUT" | cut -f1)"