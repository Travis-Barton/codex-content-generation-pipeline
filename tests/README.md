# Agent-Native E2E Testing

This repo treats end-to-end agent tests as declarative suites plus native Codex coordination.

## Core Pattern

1. A suite manifest lives under `tests/agent-suites/<suite-name>/suite.json`.
2. The coordinating `test` agent reads the manifest.
3. Generator, worker, and judge stages run as bounded subagents.
4. Each stage writes its substantive output to disk.
5. The coordinator passes file paths and light metadata forward.
6. Per-case and suite-level reports are written under `codex-control/test-results/`.

## What Shell Helpers Are For

Shell helpers in `scripts/` should stay lightweight.

Use them to:

- discover available suites
- validate suite manifests
- inspect the latest saved suite report

Do not use shell scripts to orchestrate generator, worker, and judge stages through nested CLI agent calls.

## Current Suite

- `editor-gate`
  Manifest: `tests/agent-suites/editor-gate/suite.json`

## Quick Commands

List suites:

```bash
./scripts/list-test-suites.sh
```

Validate one suite manifest and inspect its latest saved report:

```bash
./scripts/run-declarative-suite.sh tests/agent-suites/editor-gate/suite.json
```

Run the actual end-to-end suite:

- use the `test` skill in the app

The app-side `test` coordinator is the real execution path.
