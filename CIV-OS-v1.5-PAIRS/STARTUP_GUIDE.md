# Startup Guide (CIV-OS v1.5)

## 0) Preflight (only needed for real Claude)
export CLAUDE_BIN=claude
export CLAUDE_MODEL=sonnet-4
export CLAUDE_TIMEOUT_S=90

## 1) Mock smoke
python3 civ_os/os_launcher.py --adapter mock --turns 2 \
  --user "Architect proposes; Auditor PASS/FAIL with one receipt and TODO:. End with Because:"

## 2) Real Sonnet
python3 civ_os/os_launcher.py --adapter bash --turns 2 \
  --user "Propose the smallest safe step; include TODO:; end with Because:"

Artifacts: sessions/<id>/, logs/capsules.log.jsonl, memstore/memories.json
