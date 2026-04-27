# Agent Build Policy

This file defines the default working style for agentic system development in this repo.

## General Design Principles

1. Truncation is the enemy of LLMs.
2. Always push back on bad designs.
3. An ounce of prevention is worth a pound of cure.
4. Between:
   - `spawn_agent` = start async background work
   - `wait_agent` = block until it finishes or times out
   prefer background agents by default.
5. Use subagents aggressively. If a task is likely to take more than 10 seconds, prefer a subagent.

## Default Orchestration Pattern

For workflows in this repo, prefer native Codex agent orchestration over recursive CLI spawning.

Use this pattern by default:

1. One coordinating agent owns the workflow.
2. Specialist subagents perform bounded tasks.
3. Each specialist writes its substantive output to a file.
4. The coordinator passes file paths and light metadata to the next agent.
5. Downstream agents read artifacts from disk in their own context.

## Design Philosophy For Agentic System Development

Agentic systems bring the most value here when they can stay freeform and do not require a strict envelope.

Prefer:

- freeform agent outputs with path-based handoff
- files as durable artifacts
- paths as the main routing primitive between agents
- small and shallow machine structure
- Markdown for artifacts humans may want to inspect directly
- LLM judgment for flexible grading and recovery
- self-healing behavior over brittle determinism

Avoid:

- hard-coding the whole reasoning surface
- bloating the orchestrator with full artifact contents
- recursive `codex exec` or similar nested CLI orchestration when native subagents can do the job
- over-constraining intermediate outputs just to satisfy a rigid harness

## Practical Rule

If there is a choice between:

- a native agent coordinating subagents with file-backed artifacts
- or a rigid script that recursively launches full agent sessions

choose the native agent pattern unless there is a strong reason not to.
