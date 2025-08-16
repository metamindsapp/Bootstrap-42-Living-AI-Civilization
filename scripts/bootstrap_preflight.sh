#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/CIV-OS-v1.5-PAIRS"

echo "=== BOOTSTRAP PREFLIGHT CHECK ==="
echo "Date: $(date -u)"
echo ""

# Test 1: Mock smoke test
echo "TEST 1: Mock smoke test..."
if python3 os/os_launcher.py --adapter mock --turns 2 \
  --user "Architect proposes; Auditor PASS/FAIL with one receipt and TODO:. End with Because:"; then
  echo "✓ Mock test PASS"
else
  echo "✗ Mock test FAIL"
  exit 1
fi
echo ""

# Test 2: Real Claude connection test (if available)
echo "TEST 2: Real Claude connection..."
if command -v claude >/dev/null 2>&1; then
  echo "Found claude CLI, testing connection..."
  if python3 os/os_launcher.py --adapter bash --turns 2 \
    --user "Bootstrap preflight: respond with PASS/FAIL, one TODO:, end with Because:"; then
    echo "✓ Real Claude test PASS"
  else
    echo "✗ Real Claude test FAIL"
    exit 1
  fi
else
  echo "⚠ Claude CLI not found, skipping real test"
fi
echo ""

# Test 3: Check audit trail
echo "TEST 3: Audit trail verification..."
if [ -f "logs/capsules.log.jsonl" ] && [ -f "logs/pairs.log.jsonl" ]; then
  CAPSULE_COUNT=$(wc -l < logs/capsules.log.jsonl)
  PAIRS_COUNT=$(wc -l < logs/pairs.log.jsonl)
  echo "✓ Found $CAPSULE_COUNT capsules, $PAIRS_COUNT pairs"
  
  # Check for receipts in pairs
  if grep -q '"receipt":true' logs/pairs.log.jsonl; then
    echo "✓ Receipt generation working"
  else
    echo "⚠ No valid receipts found in pairs log"
  fi
else
  echo "✗ Missing audit logs"
  exit 1
fi
echo ""

# Test 4: Session artifacts
echo "TEST 4: Session artifacts..."
LATEST_SESSION=$(ls -1t sessions/ | head -1 2>/dev/null || echo "")
if [ -n "$LATEST_SESSION" ] && [ -d "sessions/$LATEST_SESSION" ]; then
  echo "✓ Latest session: $LATEST_SESSION"
  
  if ls sessions/$LATEST_SESSION/*.txt >/dev/null 2>&1; then
    echo "✓ Session files present"
  else
    echo "✗ Missing session files"
    exit 1
  fi
else
  echo "✗ No sessions found"
  exit 1
fi

echo ""
echo "=== PREFLIGHT COMPLETE ==="
echo "System ready for bootstrap operations."