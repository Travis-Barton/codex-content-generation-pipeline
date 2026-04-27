# Agent-Native Test Suite Format

Test suites in this repo are declarative.

They live under:

- `tests/agent-suites/<suite-name>/suite.json`

## Why

The suite definition should be stable on disk, while execution should happen through native Codex agent orchestration.

Avoid recursive `codex exec` harnesses for generator/editor/judge loops.
Shell scripts in `scripts/` may validate or inspect suite manifests and latest reports, but they should not be the place where the multi-agent execution itself happens.

## Required Fields

```json
{
  "name": "editor-gate",
  "description": "Short description",
  "results_dir": "codex-control/test-results/editor-gate",
  "fixture_dir": "skills/editor-subagent/references/test-fixtures",
  "coordinator_notes": [
    "instructions for the coordinating test agent"
  ],
  "cases": [
    {
      "name": "approve-clean-research-packet",
      "prompt_file": "approve-clean-research-packet.prompt.md",
      "expected_file": "approve-clean-research-packet.expected.json",
      "generator_agent": "default",
      "worker_agent": "starter_editor",
      "judge_agent": "default"
    }
  ]
}
```

## Execution Pattern

For each case, the coordinating `test` agent should:

1. read the suite manifest
2. read the fixture prompt and expected JSON
3. spawn a generator subagent
4. have the generator write the synthetic artifact to disk
5. spawn the worker under test on that artifact
6. have the worker write a human-readable memo plus a light routing envelope
7. spawn a judge subagent
8. have the judge compare expected behavior vs actual behavior
9. write a per-case result file and update the suite summary

Use the default file conventions in `coordinator-loop.md` and the reporting shapes in `report-format.md`.

## Output Convention

Prefer:

- generated artifact under `codex-control/test-artifacts/`
- per-case outputs under the suite `results_dir`
- Markdown for review memos and final human-readable case summaries
- JSON only for light metadata and machine-checkable summaries
