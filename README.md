# starter-plugin

Hybrid multi-agent scaffold for Codex.

Repo-level agent workflow policy lives in [AGENTS.md](/home/agent/plugins/starter-plugin/AGENTS.md).

## What lives where

- Native custom subagents live in `~/.codex/agents/`.
- Shared prompts, role instructions, contracts, and memory live in this plugin.
- The plugin-local skills are attached to the native subagents through `[[skills.config]]`.

## Native agents

- `starter_orchestrator`: coordinates the workflow and decides when to delegate
- `starter_researcher`: gathers evidence and source-backed findings
- `starter_writer`: turns inputs into structured drafts
- `starter_editor`: revises drafts for clarity, correctness, and release quality
- `starter_human_in_the_loop`: packages questions, approvals, and status for a human

The agent TOML files are in:

- `/home/agent/.codex/agents/`

## Plugin layout

- `.codex-plugin/plugin.json`: plugin manifest
- `agents/openai.yaml`: plugin-level UI metadata
- `skills/`: role and orchestration skills attached to the native agents
- `contracts/handoff-envelope.md`: shared handoff schema between agents
- `state/*.json`: durable role memory files that can be reloaded across runs

## Important distinction

- Edit a role's behavior in the plugin skill, for example `skills/writer-subagent/SKILL.md`.
- Register a native subagent in `~/.codex/agents/*.toml`.
- Persistent context comes from the `state/*.json` files, not from the subagent thread alone.

## Suggested use

Start work with `starter_orchestrator` when you want the full loop.
Use the role-specific agents directly when you want a narrow pass from one specialist.
Use the `test` skill when you want to run all discovered repo test suites through the native agent coordinator.

Cron or any external launcher should target the native orchestrator. This plugin does not schedule jobs by itself.

## Startup behavior

The orchestrator now has an explicit bootstrap path for sessions that begin without live control-state files.
See `skills/orchestrate-agent-ecosystem/references/startup.md`.

The intended behavior is:

- missing `codex-control/*.json` is treated as startup, not normal runtime
- the orchestrator should bootstrap truthful initial state when it can
- otherwise it should emit one clear structured ask for initialization instead of repeatedly inferring status from stale memory
- artifact files should live in `codex-control/outbox/` and be referenced from control state rather than copied inline through the orchestrator
- prefer human-readable artifact files when possible and keep machine envelopes light
- test suites should be declarative and agent-native, with manifests under `tests/agent-suites/`

## E2E Testing

End-to-end agent tests in this repo are declarative and agent-native.

- suite manifests live under `tests/agent-suites/`
- the app-side `test` skill is the real coordinator
- generator, worker, and judge stages should write files and pass paths
- shell helpers should only discover or validate suites

See [tests/README.md](/home/agent/plugins/starter-plugin/tests/README.md) for the testing model.

## Design Philosophy

- use files as durable artifacts and paths as the main routing primitive between agents
- keep strict machine structure small and shallow; do not hard-code the whole reasoning surface
- prefer Markdown for artifacts humans may want to inspect directly
- use LLM judgment for flexible grading and recovery instead of over-constraining every intermediate output
- accept that the system is probabilistic and aim for self-healing behavior instead of brittle determinism

To reset the live orchestrator runtime state and force the next run back through startup mode, run:

```bash
./scripts/wipe-everything.sh
```
