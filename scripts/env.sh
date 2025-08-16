#!/usr/bin/env bash
# scripts/env.sh - Consistent environment for all claude operations

export PATH="$HOME/.nvm/versions/node/v20.19.1/bin:$HOME/.local/bin:/usr/local/bin:$PATH"
export CLAUDE_BIN=claude
export CLAUDE_MODEL=sonnet
export CLAUDE_TIMEOUT_S=90
export CLAUDE_RETRIES=0