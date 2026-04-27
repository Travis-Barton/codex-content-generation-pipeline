#!/usr/bin/env python3

import json
import sys
from pathlib import Path


ROOT = Path("/home/agent/plugins/starter-plugin")
SUITES_DIR = ROOT / "tests" / "agent-suites"


def main():
    suite_files = sorted(SUITES_DIR.glob("*/suite.json"))
    if not suite_files:
        print("No agent-native test suites found.", file=sys.stderr)
        return 1

    for suite_file in suite_files:
        data = json.loads(suite_file.read_text())
        name = data.get("name", suite_file.parent.name)
        description = data.get("description", "")
        print(f"{name}\t{suite_file.relative_to(ROOT)}\t{description}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
