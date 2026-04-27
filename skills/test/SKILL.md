---
name: test
description: Run all repo test suites through native Codex subagent orchestration and report which suites passed or failed plus where their artifacts were written. Use when the user asks to run tests, execute the test repo, validate agent suites, or use /test.
---

# Test

Use this skill to run the repo's test suites in one place.

## Default Behavior

- Prefer to run the whole test workflow in a coordinating subagent.
- Discover declarative test suites under `tests/agent-suites/*/suite.json`.
- Treat each suite manifest as an independent test surface.
- Preserve generated artifacts and reports; do not delete them unless the user asks.

## Discovery

Read these references before running a suite:

- `references/suite-format.md`
- `references/coordinator-loop.md`
- `references/report-format.md`

Then discover suite manifests with:

- `./scripts/list-test-suites.sh`

That keeps suite definitions stable on disk while the actual execution remains agent-native.
If you need a quick manifest sanity check from the shell, use:

- `./scripts/run-declarative-suite.sh <suite-manifest>`

That helper validates the manifest and prints the latest saved suite status only. It does not execute the generator/worker/judge loop.

## Workflow

1. Check which suites are available with:
   `./scripts/list-test-suites.sh`
2. For each selected suite, read its `suite.json`.
3. Create or confirm the suite `results_dir` and `codex-control/test-artifacts/`.
4. For each case in manifest order, run the explicit coordinator loop from `references/coordinator-loop.md`.
5. Write per-case artifacts under the suite `results_dir`.
5. Summarize:
   - which suites ran
   - pass/fail status
   - where reports or artifacts were written
   - the first useful failure signal for each failing suite

## Native Pattern

Do not use recursive `codex exec` to run generator/worker/judge stages.

Prefer this pattern instead:

1. coordinating test agent owns the suite
2. bounded stage subagents do the actual work
3. every stage writes files to disk
4. paths and light metadata move between stages
5. final summary is written after all cases are judged

Do not stop at the first failed case unless the suite is fundamentally blocked.
Keep walking the remaining cases so the report captures the whole suite state.

## Output

Keep the summary compact.
Prefer file paths over pasted artifact contents.

Always write:

- a per-case machine summary JSON
- a per-case human summary Markdown
- a suite-level `report.json`
- a suite-level `report.md`

When a suite fails, include:

- the suite script name
- the exit status if useful
- the main failure reason
- the report path if one was produced

When a suite is declarative rather than script-backed, report the suite name and manifest path instead of a script name.

## Notes

- The suite manifest is the main contract; new suites should expose themselves under `tests/agent-suites/`.
- Do not invent test results from fixture descriptions alone; actually run the generator, worker, and judge stages.
- Scripts in `scripts/` should be lightweight discovery or utility helpers, not nested agent harnesses.
- The coordinating `test` agent is responsible for walking every case in the manifest systematically, not just validating a single example.
