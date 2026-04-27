#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONTROL_DIR="$ROOT_DIR/codex-control"

echo "Resetting orchestrator runtime state in $CONTROL_DIR"

rm -rf "$CONTROL_DIR"
mkdir -p "$CONTROL_DIR/inbox" "$CONTROL_DIR/outbox"

cat <<EOF
Done.

Next orchestrator run will start in bootstrap mode because these files are now absent:
- $CONTROL_DIR/status.json
- $CONTROL_DIR/asks.json
- $CONTROL_DIR/standup-latest.json
- $CONTROL_DIR/approvals.json
EOF
