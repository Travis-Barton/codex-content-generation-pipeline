#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path
from typing import Any


REPO_ROOT = Path("/home/agent/plugins/starter-plugin")
REQUIRED_TOP_LEVEL_FIELDS = [
    "name",
    "description",
    "results_dir",
    "fixture_dir",
    "cases",
]
REQUIRED_CASE_FIELDS = [
    "name",
    "prompt_file",
    "expected_file",
    "generator_agent",
    "worker_agent",
    "judge_agent",
]


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def check(condition: bool, ok_message: str, fail_message: str, errors: list[str]) -> None:
    if condition:
        print(f"OK: {ok_message}")
    else:
        print(f"ERROR: {fail_message}", file=sys.stderr)
        errors.append(fail_message)


def validate_case(case: dict[str, Any], fixture_dir: Path, errors: list[str]) -> None:
    case_name = case.get("name", "<unnamed>")
    missing_case_fields = [field for field in REQUIRED_CASE_FIELDS if field not in case]
    if missing_case_fields:
        message = f"case '{case_name}' is missing fields: {', '.join(missing_case_fields)}"
        print(f"ERROR: {message}", file=sys.stderr)
        errors.append(message)
        return

    prompt_path = fixture_dir / case["prompt_file"]
    expected_path = fixture_dir / case["expected_file"]
    print(f"- {case_name}")
    print(f"  prompt:   {prompt_path.relative_to(REPO_ROOT)}")
    print(f"  expected: {expected_path.relative_to(REPO_ROOT)}")
    print(
        "  agents:   "
        f"generator={case['generator_agent']} "
        f"worker={case['worker_agent']} "
        f"judge={case['judge_agent']}"
    )

    if not prompt_path.exists():
        errors.append(f"case '{case_name}' prompt file is missing: {prompt_path}")
        print(
            f"ERROR: case '{case_name}' prompt file is missing: {prompt_path}",
            file=sys.stderr,
        )
    if not expected_path.exists():
        errors.append(f"case '{case_name}' expected file is missing: {expected_path}")
        print(
            f"ERROR: case '{case_name}' expected file is missing: {expected_path}",
            file=sys.stderr,
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a declarative suite manifest and summarize its current e2e status."
    )
    parser.add_argument("manifest", help="Path to suite.json")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = (REPO_ROOT / manifest_path).resolve()

    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}", file=sys.stderr)
        return 1

    suite = read_json(manifest_path)
    errors: list[str] = []
    missing_top_level_fields = [
        field for field in REQUIRED_TOP_LEVEL_FIELDS if field not in suite
    ]
    if missing_top_level_fields:
        print(
            "ERROR: manifest is missing top-level fields: "
            + ", ".join(missing_top_level_fields),
            file=sys.stderr,
        )
        return 1

    results_dir = REPO_ROOT / suite["results_dir"]
    fixture_dir = REPO_ROOT / suite["fixture_dir"]
    report_path = results_dir / "report.json"

    print(f"Suite: {suite['name']}")
    print(f"Manifest: {manifest_path}")
    print(f"Results dir: {results_dir}")
    print(f"Fixture dir: {fixture_dir}")
    print()
    print(suite["description"])
    print()

    check(
        fixture_dir.exists(),
        f"fixture directory exists: {fixture_dir.relative_to(REPO_ROOT)}",
        f"fixture directory is missing: {fixture_dir}",
        errors,
    )
    check(
        isinstance(suite["cases"], list) and len(suite["cases"]) > 0,
        f"manifest has {len(suite['cases'])} case(s)",
        "manifest must declare at least one case",
        errors,
    )

    print()
    print("This repo uses native agent orchestration for declarative suites.")
    print("This helper validates the manifest and reports the latest saved suite status.")
    print("Do not run generator/worker/judge stages through nested `codex exec` from this script.")
    print()
    print("Use the `test` skill in the app to execute this suite end-to-end.")
    print()
    print("Cases:")
    for case in suite.get("cases", []):
        validate_case(case, fixture_dir, errors)

    print()
    if report_path.exists():
        report = read_json(report_path)
        print("Latest saved report:")
        print(f"- generated_at: {report.get('generated_at', 'unknown')}")
        print(f"- total_cases:   {report.get('total_cases', 'unknown')}")
        print(f"- pass_count:    {report.get('pass_count', 'unknown')}")
        print(f"- fail_count:    {report.get('fail_count', 'unknown')}")
    else:
        print("Latest saved report: none")

    if errors:
        print()
        print(f"Validation failed with {len(errors)} issue(s).", file=sys.stderr)
        return 1

    print()
    print("Manifest validation passed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
