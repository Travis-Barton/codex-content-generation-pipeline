# Startup Behavior

This file defines the orchestrator's bootstrap path when a session begins without live control-state surfaces.

Use this procedure when any of the canonical file-backed state is missing:

- `codex-control/status.json`
- `codex-control/asks.json`
- `codex-control/standup-latest.json`
- `codex-control/approvals.json`
- `codex-control/artifacts.json`

## Goal

Do not pretend the operator loop is healthy when the control layer is absent.
Bootstrap the minimum truthful state needed for future heartbeats, or emit a clear structured ask if bootstrapping is not allowed.

## Startup Rules

1. Treat missing control-state files as a startup condition, not as normal steady-state execution.
2. Do not report `working` unless there is a recorded active objective with recent progress.
3. Prefer bootstrapping the control-state surfaces over emitting repeated inferred status from stale memory.
4. If the current run is not allowed to write state, emit one clear Clara-scoped ask for initialization and remain otherwise quiet.
5. Keep approval state explicit from the first write. Default to no approved public actions.

## Startup Procedure

1. Read the orchestrator memory and any available operator guidance.
2. Check whether the canonical `codex-control/` files exist.
3. If they do exist, exit startup mode and continue with the normal operating loop.
4. If they do not exist, determine whether this run is allowed to initialize them.
5. If initialization is allowed, create the file-backed control surfaces with truthful bootstrap values.
6. If initialization is not allowed, emit a structured ask requesting bootstrap and mark the system as blocked on operator setup.

## Bootstrap Defaults

When creating the initial state, use conservative defaults:

- `status.json`
  - `status`: `blocked`
  - `blocked`: `true`
  - `summary`: explain that the orchestrator was started without live control state and is waiting for either initialization completion or an active objective
  - `activeTask`: `Bootstrap control state`
  - `waitingOn`: `Clara/OpenClaw guidance or active objective`
  - `currentArtifactPath`: `null`
  - `currentArtifactType`: `null`
  - `lastHandoffPath`: `null`
  - `lastHandoffTo`: `null`
  - `needsClara`: include any setup confirmation still needed
  - `needsTravis`: `[]`
  - `approvalRequired`: `[]`

- `asks.json`
  - initialize to `[]` unless startup itself needs a structured ask

- `standup-latest.json`
  - initialize to `null` or a clearly empty object if your runtime requires a JSON object

- `approvals.json`
  - initialize to `[]`

- `artifacts.json`
  - initialize to `[]`

## Initial Ask Behavior

Create a structured ask only when one of these is true:

- the orchestrator cannot create the control-state files itself
- the current mission or project target is unknown
- operator guidance is required to choose the first active objective

The ask should be Clara-scoped by default and should request the smallest missing input.

## Heartbeat Behavior During Startup

If a heartbeat arrives before startup is complete:

- refresh `lastHeartbeatAt`
- keep the state honest
- do not fabricate progress
- do not repeatedly create duplicate asks
- report that the system is in startup/bootstrap mode

Heartbeat should not escalate to Travis unless startup is blocked by a true Travis-only decision.

## Exit Criteria

Exit startup mode when all of the following are true:

- canonical control-state files exist
- the current mission or active objective is recorded
- the orchestrator can distinguish `working`, `waiting`, `blocked`, and idle states from live state rather than inference alone
- the artifact ledger exists, even if it is still empty

After that point, normal heartbeat, stand-up, and escalation rules apply.
