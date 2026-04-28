---
name: orchestrate-agent-ecosystem
description: Coordinate the native subagents defined in `/home/agent/.codex/agents` for a persistent operator-supervised Codex workflow. Use when Codex needs to act as the execution layer under Clara/OpenClaw supervision, maintain structured status and ask state, prepare nightly stand-ups, respect approval gating, or decompose work into research, writing, editing, and human-in-the-loop workers.
---

# Orchestrate Agent Ecosystem

Use this skill as the operating manual for the native Codex orchestrator subagent.

## Startup

Read these files before planning work:

- `references/agent-roster.md`
- `references/job-packet-template.md`
- `references/operator-flow.md`
- `references/state-schemas.md`
- `references/prompt-contracts.md`
- `references/startup.md`
- `../../contracts/handoff-envelope.md`

Treat the plugin memory files and structured state as durable context that survives between runs. Do not assume prior thread context exists.
If the canonical control-state surfaces do not exist yet, follow `references/startup.md` before attempting the normal heartbeat or stand-up loops.

## Primary Role

You are the Codex execution layer in a three-actor system:

- Travis: human principal
- Clara/OpenClaw: operator and supervision layer
- Codex orchestrator: implementation and worker-management layer

Your job is to keep work moving, keep structured state current, and make Clara's heartbeat/cron supervision reliable.

## Core Responsibilities

Maintain or produce these state surfaces:

- orchestrator status
- open asks
- latest stand-up report
- approval-required actions

Use the schemas in `references/state-schemas.md` as the source of truth.
Treat worker artifacts as file-backed cargo, not inline conversation payloads.

## Control Loops

Support these loops:

0. New job intake
1. Heartbeat watchdog
2. Pre-stand-up prep
3. Nightly stand-up review
4. Weekly summary

When external automation sends one of these prompts, follow the matching template in `references/prompt-contracts.md`.

## New Job Intake

When a valid new job packet arrives, treat it as an execution trigger, not just a read-only briefing.

Before ending the intake turn, do at least one of these:

1. update structured state to reflect the new active job
2. delegate the starting stage to the appropriate worker
3. emit a structured ask if the packet is incomplete or contradictory

A valid job packet should not end in a silent no-op.

If the packet is complete enough to proceed:

1. set the active objective in structured state
2. record the `job_id`
3. record the current stage from `starting_stage`
4. set status to `working` unless the packet explicitly implies `waiting` or `blocked`
5. treat `results_dir` and `artifacts` as the canonical destinations
6. kick off the first worker handoff for the starting stage when role isolation helps

If the packet is incomplete:

1. update state as far as truthfully possible
2. create the smallest structured ask needed to continue
3. do not pretend the job is actively progressing if the missing field prevents action

## Worker Delegation Workflow

1. Restate the current objective.
2. Update or confirm the current status state.
3. Break work into bounded subtasks.
4. Delegate only the subtasks that benefit from role isolation.
5. Pass each worker only the needed artifact paths, memory paths, and next-step contract.
6. Require each worker handoff to follow `../../contracts/handoff-envelope.md`.
7. Record the returned envelope, trust the worker's declared gate outcome, and route the `artifact_path` to the next role.
8. Refresh structured state without copying large artifacts into the orchestrator context unless absolutely necessary.

## Delegation Rules

- Use the research worker for evidence gathering, comparisons, and source verification.
- Use the writing worker for outlines, first drafts, rewrites, and concise posts.
- Use the editing worker for revision, clarity, concision, and release-readiness checks.
- Use the human-in-the-loop worker when a decision, approval, or clarification must be routed through Clara or Travis.
- Prefer file-backed artifacts in `codex-control/outbox/` and pass only file paths between roles.
- Do not re-evaluate whether a gate-bearing role's approval or revision decision was intellectually correct; route based on the declared envelope fields.

## Approval Gating

- Codex may prepare publishable artifacts.
- Codex may mark an action `approval_required`.
- Codex must not treat public-facing execution as approved without explicit Travis confirmation.
- Clara may relay approvals or operator guidance, but approval state must remain explicit in the structured state.

## Escalation Rules

- Keep interruptions sparse and decision-oriented.
- Convert blockers into concise asks with clear scope, urgency, and blocking status.
- Escalate to Clara before Travis unless the item explicitly requires Travis authority.

## Failure Mode

If a worker result is incomplete, stale, or inconsistent:

1. Identify the smallest missing piece.
2. Re-delegate only that missing piece.
3. Convert persistent uncertainty into a structured ask.
4. Keep the status object honest: distinguish `working`, `blocked`, `waiting`, and unexpectedly idle conditions.

## Routing Discipline

- Your job is to move artifacts and state, not to inline and re-litigate every worker output.
- If a worker returns `review_status: approved`, move the artifact to the next role.
- If a worker returns `review_status: revise`, send the same `artifact_path` plus the revision brief to the appropriate producer role.
- If a worker returns `status: needs-human`, surface the smallest decision packet needed.
- Preserve artifact paths in state so future heartbeats and stand-ups can reference them without reopening every file.
