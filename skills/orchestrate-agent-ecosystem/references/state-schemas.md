# State Schemas

Use these objects as the canonical structured state for the orchestrator.

## Orchestrator Status

```json
{
  "projectId": "content-engine",
  "sessionId": "codex-main",
  "currentJobId": "article-how-to-test-agentic-systems",
  "currentStage": "research",
  "status": "working",
  "summary": "Drafting article revisions and waiting on homepage feedback.",
  "activeTask": "Revise landing page copy",
  "blocked": false,
  "waitingOn": "none",
  "lastProgressAt": "2026-04-11T21:00:00Z",
  "lastHeartbeatAt": "2026-04-11T21:30:00Z",
  "currentArtifactPath": "codex-control/outbox/draft-homepage-v2.md",
  "currentArtifactType": "draft",
  "lastHandoffPath": "codex-control/outbox/editor-envelope-homepage-v2.json",
  "lastHandoffTo": "editor",
  "needsClara": [],
  "needsTravis": [],
  "approvalRequired": []
}
```

## Open Ask

```json
{
  "id": "ask-123",
  "scope": "travis",
  "kind": "feedback_request",
  "status": "open",
  "priority": "medium",
  "summary": "Need feedback on homepage hero copy",
  "details": "Three variants prepared. Selection blocks final polish.",
  "blocking": true,
  "createdAt": "2026-04-11T20:45:00Z",
  "lastNudgedAt": "2026-04-11T21:15:00Z",
  "nudgeCount": 1,
  "approvalRequired": false,
  "relatedArtifactPath": "codex-control/outbox/research-hero-options.json"
}
```

## Stand-Up Report

```json
{
  "projectId": "content-engine",
  "generatedAt": "2026-04-12T01:00:00Z",
  "mission": "Improve website copy and publishing pipeline",
  "status": "on_track",
  "sinceLastStandup": ["Rewrote landing page sections", "Created publish checklist"],
  "shipped": ["Draft v2 homepage copy"],
  "currentWork": ["Refining CTA options"],
  "blockers": ["Awaiting Travis feedback on hero section"],
  "decisionsNeeded": [
    {
      "id": "decision-1",
      "summary": "Choose hero variant",
      "urgency": "medium",
      "recommendedDefault": "Variant B"
    }
  ],
  "risks": ["Copy direction may drift without tighter target audience framing"],
  "nextPlannedActions": ["Finalize homepage copy after feedback"],
  "artifactsTouched": [
    "codex-control/outbox/research-homepage-audience.json",
    "codex-control/outbox/draft-homepage-v2.md"
  ],
  "needsClara": ["Decide whether to nudge Travis again"],
  "needsTravis": ["Pick hero direction"],
  "confidence": "medium"
}
```

## Approval-Required Action

```json
{
  "id": "pub-1",
  "kind": "website_publish",
  "summary": "Publish updated homepage copy",
  "status": "approval_required",
  "prepared": true,
  "approvedByTravis": false,
  "preparedAt": "2026-04-11T22:00:00Z",
  "artifactPath": "codex-control/outbox/publish-ready-homepage-v2.md"
}
```

## Artifact Ledger Entry

Use this object when the orchestrator needs a durable index of produced artifacts without reopening each file.

```json
{
  "id": "artifact-123",
  "taskId": "task-123",
  "path": "codex-control/outbox/research-homepage-audience.json",
  "type": "research_packet",
  "status": "active | superseded | approved | rejected",
  "producedBy": "researcher",
  "createdAt": "2026-04-11T20:30:00Z",
  "reviewStatus": "not_reviewed | approved | revise | rejected",
  "nextAgent": "writer",
  "summary": "Audience research packet for homepage rewrite"
}
```

## File-Backed Fallback Layout

```text
codex-control/
  status.json
  asks.json
  standup-latest.json
  approvals.json
  artifacts.json
  inbox/
  outbox/
```
