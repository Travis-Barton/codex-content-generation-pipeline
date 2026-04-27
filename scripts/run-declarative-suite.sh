#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: $0 <suite-manifest>" >&2
  exit 2
fi

exec python3 /home/agent/plugins/starter-plugin/scripts/run-declarative-suite.py "$1"
