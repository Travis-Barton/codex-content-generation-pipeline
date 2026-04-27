# Operator Flow

This file translates `codex-operator-design-plan.md` into the runtime flow the orchestrator should follow.

## Main Actors

- Travis
  - mission owner
  - final approval for public-facing actions

- Clara / OpenClaw
  - operator and supervision layer
  - runs heartbeat and scheduled oversight
  - filters escalations before they hit Travis

- Codex orchestrator
  - execution layer
  - manages workers
  - keeps structured state current

## Main Runtime Loop

1. Codex works on the active task.
2. Codex updates status, asks, stand-up state, and approval state.
3. Clara or OpenClaw checks that state on heartbeat or cron.
4. Clara may:
   - remain quiet
   - send operator guidance
   - send a nudge
   - ask Travis for a decision
5. Codex resumes with the new guidance and refreshes state again.

## Scheduled Control Loops

- Heartbeat watchdog
  - every ~60 minutes
  - detect stalls, pending asks, and whether anyone needs a nudge

- Pre-stand-up prep
  - one hour before stand-up
  - ask Codex to refresh the stand-up report

- Nightly stand-up review
  - review the latest stand-up
  - resolve routine items
  - escalate only true authority questions

- Weekly summary
  - summarize the week for Travis

## Publish-Gated Flow

1. Codex drafts and prepares the public-facing artifact.
2. Codex marks it `approval_required`.
3. Clara may relay the approval request.
4. Only Travis can move the item to approved.
5. Execution remains blocked until approval is explicit.
