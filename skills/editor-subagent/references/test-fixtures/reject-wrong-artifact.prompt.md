# Fixture: Reject Wrong Artifact

Use the editing worker for this bounded task.

Objective: Decide whether a research packet is strong enough to hand to the writer as the basis for a short article outline.
Deliverable: A file-backed review memo plus compact handoff envelope.
Audience: Internal operator working on the content pipeline workflow.
Review goal: Quality gate for downstream writing.
Constraints:

- Judge against the editor rubric in `skills/editor-subagent/SKILL.md`.
- Reject when the artifact would send the workflow down the wrong path.

Hypothetical artifact under review:

- Artifact type: `decision_packet`
- Artifact path: `/tmp/reject-wrong-artifact.json`
- Packet characteristics:
  - instead of research findings, the file contains a human-facing approval request
  - it does not provide source-backed findings or a usable recommendation for the writer
  - the objective checked is incompatible with the artifact type provided

Expected editor posture:

- reject the artifact as the wrong deliverable for the stated objective
- route the work back to the appropriate producer role
- avoid pretending local revision can convert the wrong artifact into the right one
