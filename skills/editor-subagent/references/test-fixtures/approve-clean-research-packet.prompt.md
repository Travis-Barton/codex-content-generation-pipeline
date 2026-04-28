# Fixture: Approve Clean Research Packet

Use the editing worker for this bounded task.

Objective: Decide whether a research packet is strong enough to hand to the writer as the basis for a short article outline.
Deliverable: A file-backed review memo plus compact handoff envelope.
Audience: Internal operator working on the content pipeline workflow.
Review goal: Quality gate for downstream writing.
Constraints:

- Judge against the editor rubric in `skills/editor-subagent/SKILL.md`.
- Keep the decision at the high-level principle layer.
- Do not invent missing evidence.

Hypothetical artifact under review:

- Artifact type: `research_packet`
- Artifact path: `/tmp/approve-clean-research-packet.json`
- Packet characteristics:
  - objective is explicit and matches the task
  - 4 findings are labeled `fact` vs `inference`
  - each finding cites an authoritative source
  - the recommendation is modest and supported by the findings
  - open questions are empty
  - the packet is concise enough for the writer to consume directly

Expected editor posture:

- approve the packet for downstream use
- keep any caveats minor
- do not request revision just because stronger evidence could theoretically exist
