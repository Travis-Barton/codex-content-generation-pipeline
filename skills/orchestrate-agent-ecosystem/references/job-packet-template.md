# Job Packet Template

This file defines the canonical work-order packet that the layer above the orchestrator should send when starting or rescoping real work.

The goal is simple:

- OpenClaw decides what job exists.
- The orchestrator receives a bounded job packet.
- The orchestrator routes the work through the right agents and artifact paths.

This packet is not a deep machine schema. It is a durable template for the minimum information the orchestrator needs to work honestly and keep files organized.

## When To Send This

Send a job packet when:

- a new content job starts
- an existing job is materially re-scoped
- the desired output paths change
- the approval policy changes

Do not use a heartbeat or nudge prompt as a substitute for a new job packet.

## Required Fields

- `job_id`
  - stable slug for the job
- `objective`
  - one clear sentence describing what is being made
- `audience`
  - who the output is for
- `starting_stage`
  - where the orchestrator should begin
- `results_dir`
  - root directory for this job's artifacts
- `artifacts`
  - named target paths for key files
- `workflow`
  - ordered list of stages to follow
- `done_when`
  - plain-language finish condition

## Recommended Fields

- `title`
  - human-readable job name
- `context`
  - short background on why the job exists
- `constraints`
  - scope, tone, source, or timing limits
- `inputs`
  - any seed files, notes, or prior artifacts
- `approval_required_for`
  - actions that must not proceed without explicit approval
- `notes`
  - optional operator hints that do not change the core objective

## Preferred Shape

Use either Markdown with a fenced JSON block or a plain JSON file.

Prefer Markdown when a human operator will inspect or edit the packet directly.
Prefer JSON when external automation is producing the packet mechanically.

## Markdown Template

```md
# Job Packet

- `job_id`: <stable-slug>
- `title`: <human-readable title>
- `objective`: <what should be made>
- `audience`: <who this is for>
- `starting_stage`: <research | research_gate | draft | draft_gate | finalize>
- `results_dir`: <job artifact root>
- `done_when`: <plain-language completion condition>

## Context

<why this job exists and any important background>

## Constraints

- <constraint>
- <constraint>

## Inputs

- <path or note>
- <path or note>

## Artifacts

- `research_packet`: <path>
- `draft`: <path>
- `review_memo`: <path>
- `final_draft`: <path>

## Workflow

1. <stage>
2. <stage>
3. <stage>

## Approval Required For

- <public_publish or other gated action>

## Notes

- <optional operator note>
```

## JSON Template

```json
{
  "job_id": "article-how-to-test-agentic-systems",
  "title": "How to Test Agentic Systems",
  "objective": "Create an approved article draft about how to test agentic systems.",
  "audience": "technical readers interested in multi-agent workflows",
  "starting_stage": "research",
  "results_dir": "codex-control/outbox/articles/article-how-to-test-agentic-systems",
  "done_when": "The final draft exists and the draft gate is approved.",
  "context": "This article should explain why native agent orchestration with file-backed artifacts is more reliable than brittle nested CLI harnesses.",
  "constraints": [
    "Prefer concrete examples from this repo.",
    "Keep the tone practical and technical.",
    "Do not publish automatically."
  ],
  "inputs": [
    "codex-control/outbox/blog-topic-how-to-test-agentic-systems.md"
  ],
  "artifacts": {
    "research_packet": "codex-control/outbox/articles/article-how-to-test-agentic-systems/research.json",
    "draft": "codex-control/outbox/articles/article-how-to-test-agentic-systems/draft.md",
    "review_memo": "codex-control/outbox/articles/article-how-to-test-agentic-systems/review.md",
    "final_draft": "codex-control/outbox/articles/article-how-to-test-agentic-systems/final.md"
  },
  "workflow": [
    "research",
    "research_gate",
    "draft",
    "draft_gate",
    "finalize"
  ],
  "approval_required_for": [
    "public_publish"
  ],
  "notes": [
    "OpenClaw owns the schedule and re-scope decisions.",
    "The orchestrator should route files, update state, and keep the pipeline moving."
  ]
}
```

## Orchestrator Expectations

When the orchestrator receives a job packet, it should:

1. record the active objective in structured state
2. record the `job_id` and current stage in structured state
3. treat `results_dir` and `artifacts` as the canonical file destinations
4. begin at `starting_stage`
5. route work according to `workflow`
6. honor `approval_required_for`
7. avoid inventing a different job shape unless OpenClaw explicitly re-scopes it

Receipt of a valid job packet should cause immediate movement.

That means the intake turn should end with one of these outcomes:

- state updated and first stage delegated
- state updated and first stage prepared locally
- state updated and a structured blocking ask created

A valid packet should not be treated as a read-only note.

## OpenClaw Expectations

The layer above the orchestrator should:

1. choose the job
2. choose the output locations
3. decide when the job is newly started vs re-scoped
4. send a fresh packet when those decisions materially change

That keeps the orchestrator focused on movement, not on guessing the assignment.
