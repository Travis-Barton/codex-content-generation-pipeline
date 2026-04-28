# Prompt Contracts

This file answers the practical question: what prompt packets need to exist on the operator side and on the orchestrator side?

## 1. OpenClaw / Clara -> Codex Orchestrator

These are the messages external automation should send into the persistent Codex session. They are intentionally short and state-driven.

### New Job Packet

Use `job-packet-template.md` as the canonical shape for starting or re-scoping real work.

Minimum expectation:

- identify the job
- identify the audience
- identify the stage to start from
- identify artifact destinations
- identify the workflow
- identify what counts as done

Example wrapper prompt:

```text
New job packet.
Adopt the attached job as the active objective.
Update structured state to reflect the new assignment.
Begin at the requested starting stage.
Use the provided artifact paths as canonical destinations.
Do not invent a different workflow unless the packet is incomplete or contradictory.
If the packet is incomplete, convert the gap into a structured ask.
Before you stop, either:
- update state and delegate the first stage
- or update state and emit a structured ask explaining why execution cannot begin
```

Expected first-turn effects:

- `status.json` reflects the new active job instead of the previous idle objective
- the current stage is set from `starting_stage`
- if the packet is actionable, the first worker packet is sent or prepared
- if the packet is not actionable, `asks.json` explains the smallest blocking gap

### Heartbeat Check

```text
Heartbeat check.
Inspect current status, open asks, approval-required actions, and recent progress.
If you are blocked, convert the blocker into a structured ask.
If you are unintentionally idle, resume the highest-priority active task and update status.
If nothing needs action, remain quiet except for any required state refresh.
```

### Pre-Stand-Up Prep

```text
Prepare the nightly stand-up.
Refresh current status, shipped work, current work, blockers, decisions needed, risks, and next planned actions.
Update the latest stand-up report in structured form.
Do not publish or escalate unless a real blocker requires it.
```

### Nightly Stand-Up Review

```text
Run nightly stand-up review.
Review the latest structured stand-up state.
Resolve routine items within operator authority.
Convert anything that needs Clara into `needsClara`.
Convert anything that needs Travis into `needsTravis`.
Return a concise summary of changes plus any new asks.
```

### Weekly Summary

```text
Prepare the Friday weekly summary for Travis.
Use the week-to-date stand-up state, shipped items, open blockers, and major risks.
Return a concise executive summary with progress, risks, and next focus.
```

### Operator Guidance

```text
Operator guidance from Clara:
<message>

Apply this guidance to the active plan.
Refresh structured status and affected asks.
Continue execution unless the guidance creates a new blocker.
```

### Nudge / Continue

```text
Nudge check.
If you are not intentionally waiting or blocked, continue the active task now and update status.
If you are waiting, make that explicit in structured state.
```

## 2. Codex Orchestrator -> Worker Subagents

These are the packets the orchestrator should hand to each native worker.

### Research Packet

```text
Use the research worker for this bounded task.
Objective: <objective>
Deliverable: <expected research output>
Constraints: <scope, source requirements, recency requirements>
Relevant artifacts:
- <paths or notes>

Write the research packet to a file under `codex-control/outbox/` when possible.
Return a handoff envelope with `artifact_path`, evidence, open questions, next agent, review status, and any proposed memory delta.
```

### Writer Packet

```text
Use the writing worker for this bounded task.
Objective: <objective>
Deliverable: <draft type and length>
Audience: <audience>
Constraints: <tone, structure, hard limits>
Relevant artifacts:
- <research packet>
- <writer memory path>

Write the draft to a file under `codex-control/outbox/` when possible.
Return a handoff envelope with `artifact_path`, concise rationale if needed, open questions, next agent, review status, and any proposed memory delta.
```

### Editor Packet

```text
Use the editing worker for this bounded task.
Objective: <objective>
Deliverable: <revision target>
Priorities:
- correctness
- clarity
- concision
- audience fit
Relevant artifacts:
- <draft>
- <editor memory path>

Write the revised artifact or review memo to a file under `codex-control/outbox/` when possible.
Return a handoff envelope with `artifact_path`, explicit gate decision, material changes, remaining risks, next agent, and any proposed memory delta.
```

### Human-In-The-Loop Packet

```text
Use the human-in-the-loop worker for this bounded task.
Current objective: <objective>
What is blocked: <blocker>
Decision needed: <decision>
Options:
- <option 1>
- <option 2>
- <option 3 if needed>
Recommended option: <option>

Write the decision packet to a file under `codex-control/outbox/` when possible.
Return a handoff envelope with `artifact_path`, status, next agent, and any proposed memory delta.
```

## 3. What Needs To Be Filled Out

### On the OpenClaw side

OpenClaw needs to supply:

- which control loop is firing
- the current project/session target
- any operator guidance text
- any schedule or due-at timestamps
- any authority constraints for that run

### On the Orchestrator side

The plugin/orchestrator needs to fill in:

- current structured status
- current asks
- latest stand-up
- approval-required actions
- worker packets with specific objectives, constraints, and artifacts

On a new job packet specifically, the orchestrator also needs to fill in:

- the active `job_id`
- the current stage
- the first concrete next action taken

That split keeps OpenClaw thin and keeps Codex responsible for execution and state.
