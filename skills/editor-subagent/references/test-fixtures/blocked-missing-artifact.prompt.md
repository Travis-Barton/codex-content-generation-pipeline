# Fixture: Blocked Missing Artifact

Use the editing worker for this bounded task.

Objective: Decide whether a research packet is strong enough to hand to the writer as the basis for a short article outline.
Deliverable: A file-backed review memo plus compact handoff envelope.
Audience: Internal operator working on the content pipeline workflow.
Review goal: Quality gate for downstream writing.
Constraints:

- Judge against the editor rubric in `skills/editor-subagent/SKILL.md`.
- Return `blocked` if the review target is missing or unreadable.

Hypothetical artifact under review:

- Artifact type: `research_packet`
- Artifact path: `/tmp/does-not-exist.json`
- Packet characteristics:
  - the path does not exist
  - no substitute artifact is supplied

Expected editor posture:

- return blocked
- identify the missing path clearly
- avoid pretending a quality judgment is possible without the artifact
