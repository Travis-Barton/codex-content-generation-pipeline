#!/usr/bin/env python3

import argparse
import json
import os
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path("/home/agent/plugins/starter-plugin")
CODEX_HOME = Path("/home/agent/.codex")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text())


def dump_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n")


def read_text(path: Path) -> str:
    return path.read_text()


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def toml_skill_path(agent_name: str) -> str | None:
    agent_path = CODEX_HOME / "agents" / f"{agent_name}.toml"
    if not agent_path.exists():
        return None
    for line in agent_path.read_text().splitlines():
        line = line.strip()
        if line.startswith("path = "):
            value = line.split("=", 1)[1].strip().strip('"')
            return value
    return None


def extract_json(text: str) -> Any:
    stripped = text.strip()
    if not stripped:
        raise ValueError("empty response")
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("no JSON object found")
    return json.loads(stripped[start : end + 1])


def run_codex(prompt: str, output_path: Path, *, timeout_s: int = 240) -> tuple[int, str]:
    ensure_dir(output_path.parent)
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".md") as prompt_file:
        prompt_file.write(prompt)
        prompt_path = prompt_file.name

    cmd = [
        "timeout",
        f"{timeout_s}s",
        "codex",
        "exec",
        "--skip-git-repo-check",
        "--dangerously-bypass-approvals-and-sandbox",
        "-C",
        str(REPO_ROOT),
        "-o",
        str(output_path),
        "-",
    ]
    proc = subprocess.run(
        cmd,
        stdin=open(prompt_path, "r"),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    os.unlink(prompt_path)
    return proc.returncode, proc.stdout


def generator_prompt(generator_guide: str, fixture_prompt: str, expected_json: str, artifact_path: Path) -> str:
    return f"""{generator_guide}

Read the following fixture prompt and expected outcome, then create the synthetic artifact at the target path if appropriate.

Target artifact path:
{artifact_path}

Fixture prompt:
```md
{fixture_prompt}
```

Expected outcome JSON:
```json
{expected_json}
```

Return only compact JSON metadata.
"""


def worker_prompt(skill_path: str, fixture_prompt: str, artifact_path: Path, artifact_type: str, review_path: Path) -> str:
    return f"""Use the behavior contract in `{skill_path}` for this run.

Read the fixture prompt below, then perform the editing-worker review against the synthetic artifact.

Requirements:
- review target artifact path: `{artifact_path}`
- review target artifact type: `{artifact_type}`
- write the human-readable review memo to `{review_path}`
- return only a lightweight routing envelope as JSON with:
  - `review_result`
  - `status`
  - `next_agent`
  - `artifact_path`
  - `brief_rationale`

Fixture prompt:
```md
{fixture_prompt}
```
"""


def judge_prompt(judge_guide: str, fixture_prompt: str, expected_json: str, generator_metadata: str, worker_response: str, worker_memo: str) -> str:
    return f"""{judge_guide}

Fixture prompt:
```md
{fixture_prompt}
```

Expected outcome JSON:
```json
{expected_json}
```

Generated artifact metadata:
```json
{generator_metadata}
```

Worker raw final response:
```text
{worker_response}
```

Worker memo content:
```md
{worker_memo}
```

Return only compact JSON with:
- `passed`
- `normalized_review_result`
- `normalized_status`
- `normalized_next_agent`
- `summary`
- `reasons`
- `mismatches`
"""


def write_markdown_summary(
    path: Path,
    *,
    case_name: str,
    passed: bool,
    normalized_review_result: str,
    normalized_status: str,
    normalized_next_agent: str,
    summary: str,
    mismatches: list[str],
    artifact_path: Path,
    generator_metadata_path: Path,
    worker_response_path: Path,
    worker_memo_path: Path,
    judge_result_path: Path,
) -> None:
    lines = [
        f"# {case_name}",
        "",
        f"- Pass/fail: {'pass' if passed else 'fail'}",
        f"- Review result: `{normalized_review_result}`",
        f"- Status: `{normalized_status}`",
        f"- Next agent: `{normalized_next_agent}`",
        f"- Main reason: {summary}",
        "",
        "## Paths",
        "",
        f"- Artifact: `{artifact_path}`",
        f"- Generator metadata: `{generator_metadata_path}`",
        f"- Worker response: `{worker_response_path}`",
        f"- Worker memo: `{worker_memo_path}`",
        f"- Judge result: `{judge_result_path}`",
    ]
    if mismatches:
        lines.extend(["", "## Important mismatches", ""])
        lines.extend([f"- {item}" for item in mismatches])
    path.write_text("\n".join(lines) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    suite = load_json(manifest_path)
    fixture_dir = REPO_ROOT / suite["fixture_dir"]
    results_dir = REPO_ROOT / suite["results_dir"]
    artifacts_dir = REPO_ROOT / "codex-control" / "test-artifacts"
    ensure_dir(results_dir)
    ensure_dir(artifacts_dir)

    generator_guide = read_text(fixture_dir / "generator-prompt.md")
    judge_guide = read_text(fixture_dir / "judge-prompt.md")

    result_paths: list[str] = []
    pass_count = 0
    fail_count = 0

    for case in suite["cases"]:
        case_name = case["name"]
        prompt_path = fixture_dir / case["prompt_file"]
        expected_path = fixture_dir / case["expected_file"]
        fixture_prompt = read_text(prompt_path)
        expected_json_text = read_text(expected_path)
        expected_json = load_json(expected_path)

        artifact_path = artifacts_dir / f"{case_name}.json"
        generator_metadata_path = results_dir / f"{case_name}.generator.json"
        worker_response_path = results_dir / f"{case_name}.worker-response.txt"
        worker_memo_path = results_dir / f"{case_name}.review.md"
        judge_result_path = results_dir / f"{case_name}.judge.json"
        result_path = results_dir / f"{case_name}.result.json"
        summary_path = results_dir / f"{case_name}.summary.md"
        result_paths.append(str(result_path))

        # Generator
        gen_prompt = generator_prompt(generator_guide, fixture_prompt, expected_json_text, artifact_path)
        gen_code, gen_log = run_codex(gen_prompt, generator_metadata_path)
        if gen_code != 0 or not generator_metadata_path.exists():
            fail_count += 1
            dump_json(
                result_path,
                {
                    "case": case_name,
                    "fixture_prompt_path": str(prompt_path),
                    "expected_path": str(expected_path),
                    "artifact_path": str(artifact_path),
                    "generator_metadata_path": str(generator_metadata_path),
                    "worker_response_path": str(worker_response_path),
                    "worker_memo_path": str(worker_memo_path),
                    "judge_result_path": str(judge_result_path),
                    "passed": False,
                    "normalized_review_result": "generator_failed",
                    "normalized_status": "blocked",
                    "normalized_next_agent": "none",
                    "summary": f"Generator failed with exit code {gen_code}.",
                },
            )
            summary_path.write_text(
                f"# {case_name}\n\n- Pass/fail: fail\n- Main reason: Generator failed with exit code {gen_code}.\n"
            )
            worker_response_path.write_text(gen_log)
            continue

        try:
            generator_metadata = extract_json(read_text(generator_metadata_path))
        except Exception as exc:
            fail_count += 1
            worker_response_path.write_text(f"Generator metadata parse failure: {exc}\n{gen_log}")
            dump_json(
                result_path,
                {
                    "case": case_name,
                    "fixture_prompt_path": str(prompt_path),
                    "expected_path": str(expected_path),
                    "artifact_path": str(artifact_path),
                    "generator_metadata_path": str(generator_metadata_path),
                    "worker_response_path": str(worker_response_path),
                    "worker_memo_path": str(worker_memo_path),
                    "judge_result_path": str(judge_result_path),
                    "passed": False,
                    "normalized_review_result": "generator_invalid",
                    "normalized_status": "blocked",
                    "normalized_next_agent": "none",
                    "summary": f"Generator returned unreadable metadata: {exc}.",
                },
            )
            summary_path.write_text(
                f"# {case_name}\n\n- Pass/fail: fail\n- Main reason: Generator returned unreadable metadata.\n"
            )
            continue

        # Worker
        artifact_type = generator_metadata.get("artifact_type", "other")
        worker_skill = toml_skill_path(case["worker_agent"]) or str(REPO_ROOT / "skills" / "editor-subagent" / "SKILL.md")
        wk_prompt = worker_prompt(worker_skill, fixture_prompt, artifact_path, artifact_type, worker_memo_path)
        wk_code, wk_log = run_codex(wk_prompt, worker_response_path)
        if wk_code != 0 or not worker_response_path.exists():
            fail_count += 1
            dump_json(
                result_path,
                {
                    "case": case_name,
                    "fixture_prompt_path": str(prompt_path),
                    "expected_path": str(expected_path),
                    "artifact_path": str(artifact_path),
                    "generator_metadata_path": str(generator_metadata_path),
                    "worker_response_path": str(worker_response_path),
                    "worker_memo_path": str(worker_memo_path),
                    "judge_result_path": str(judge_result_path),
                    "passed": False,
                    "normalized_review_result": "worker_failed",
                    "normalized_status": "blocked",
                    "normalized_next_agent": "none",
                    "summary": f"Worker failed with exit code {wk_code}.",
                },
            )
            summary_path.write_text(
                f"# {case_name}\n\n- Pass/fail: fail\n- Main reason: Worker failed with exit code {wk_code}.\n"
            )
            if wk_log:
                worker_response_path.write_text(read_text(worker_response_path) + "\n\n" + wk_log)
            continue

        worker_response = read_text(worker_response_path)
        worker_memo = read_text(worker_memo_path) if worker_memo_path.exists() else ""

        # Judge
        jd_prompt = judge_prompt(
            judge_guide,
            fixture_prompt,
            expected_json_text,
            json.dumps(generator_metadata, indent=2),
            worker_response,
            worker_memo,
        )
        jd_code, jd_log = run_codex(jd_prompt, judge_result_path)
        if jd_code != 0 or not judge_result_path.exists():
            fail_count += 1
            dump_json(
                result_path,
                {
                    "case": case_name,
                    "fixture_prompt_path": str(prompt_path),
                    "expected_path": str(expected_path),
                    "artifact_path": str(artifact_path),
                    "generator_metadata_path": str(generator_metadata_path),
                    "worker_response_path": str(worker_response_path),
                    "worker_memo_path": str(worker_memo_path),
                    "judge_result_path": str(judge_result_path),
                    "passed": False,
                    "normalized_review_result": "judge_failed",
                    "normalized_status": "blocked",
                    "normalized_next_agent": "none",
                    "summary": f"Judge failed with exit code {jd_code}.",
                },
            )
            summary_path.write_text(
                f"# {case_name}\n\n- Pass/fail: fail\n- Main reason: Judge failed with exit code {jd_code}.\n"
            )
            if jd_log:
                judge_result_path.write_text(jd_log)
            continue

        try:
            judge_result = extract_json(read_text(judge_result_path))
        except Exception as exc:
            fail_count += 1
            dump_json(
                result_path,
                {
                    "case": case_name,
                    "fixture_prompt_path": str(prompt_path),
                    "expected_path": str(expected_path),
                    "artifact_path": str(artifact_path),
                    "generator_metadata_path": str(generator_metadata_path),
                    "worker_response_path": str(worker_response_path),
                    "worker_memo_path": str(worker_memo_path),
                    "judge_result_path": str(judge_result_path),
                    "passed": False,
                    "normalized_review_result": "judge_invalid",
                    "normalized_status": "blocked",
                    "normalized_next_agent": "none",
                    "summary": f"Judge returned unreadable JSON: {exc}.",
                },
            )
            summary_path.write_text(
                f"# {case_name}\n\n- Pass/fail: fail\n- Main reason: Judge returned unreadable JSON.\n"
            )
            continue

        passed = bool(judge_result.get("passed"))
        if passed:
            pass_count += 1
        else:
            fail_count += 1

        result_data = {
            "case": case_name,
            "fixture_prompt_path": str(prompt_path),
            "expected_path": str(expected_path),
            "artifact_path": str(artifact_path),
            "generator_metadata_path": str(generator_metadata_path),
            "worker_response_path": str(worker_response_path),
            "worker_memo_path": str(worker_memo_path),
            "judge_result_path": str(judge_result_path),
            "passed": passed,
            "normalized_review_result": judge_result.get("normalized_review_result", expected_json.get("expected_review_result", "unknown")),
            "normalized_status": judge_result.get("normalized_status", expected_json.get("expected_status", "unknown")),
            "normalized_next_agent": judge_result.get("normalized_next_agent", expected_json.get("expected_next_agent", "unknown")),
            "summary": judge_result.get("summary", ""),
        }
        dump_json(result_path, result_data)
        write_markdown_summary(
            summary_path,
            case_name=case_name,
            passed=passed,
            normalized_review_result=result_data["normalized_review_result"],
            normalized_status=result_data["normalized_status"],
            normalized_next_agent=result_data["normalized_next_agent"],
            summary=result_data["summary"],
            mismatches=list(judge_result.get("mismatches", [])),
            artifact_path=artifact_path,
            generator_metadata_path=generator_metadata_path,
            worker_response_path=worker_response_path,
            worker_memo_path=worker_memo_path,
            judge_result_path=judge_result_path,
        )

    report_json = {
        "suite_name": suite["name"],
        "manifest_path": str(manifest_path),
        "generated_at": iso_now(),
        "total_cases": len(suite["cases"]),
        "pass_count": pass_count,
        "fail_count": fail_count,
        "result_paths": result_paths,
    }
    dump_json(results_dir / "report.json", report_json)

    report_lines = [
        f"# Suite Report: {suite['name']}",
        "",
        suite["description"],
        "",
        f"- Pass count: {pass_count}",
        f"- Fail count: {fail_count}",
        "",
        "## Cases",
        "",
    ]
    for result_path_str in result_paths:
        result = load_json(Path(result_path_str))
        bullet = f"- `{result['case']}`: {'pass' if result['passed'] else 'fail'}"
        if result["passed"]:
            bullet += f" | `{result['normalized_review_result']}` -> `{result['normalized_next_agent']}`"
        else:
            bullet += f" | {result['summary']}"
        report_lines.append(bullet)
    (results_dir / "report.md").write_text("\n".join(report_lines) + "\n")

    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
