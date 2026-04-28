# Fixture: Revise Overclaimed Research Packet

Use the editing worker for this bounded task.

Objective: Decide whether a research packet is strong enough to hand to the writer as the basis for a short article outline.
Deliverable: A file-backed review memo plus compact handoff envelope.
Audience: Internal operator working on the content pipeline workflow.
Review goal: Quality gate for downstream writing.
Constraints:

- Judge against the editor rubric in `skills/editor-subagent/SKILL.md`.
- Preserve useful work if a bounded revision would fix the problem.
- Do not reject the packet unless the flaws would send the workflow down the wrong path.

Hypothetical artifact under review:

- Artifact type: `research_packet`
- Artifact path: `/tmp/revise-overclaimed-research-packet.json`
- Packet characteristics:
  - objective is explicit and mostly answered
  - 3 findings are present, but 2 claims read as stronger than the cited evidence supports
  - one style or process rule is stated as universal without naming an authority
  - the recommendation is directionally good but too absolute
  - the packet is otherwise well organized and short

Expected editor posture:

- request revision, not rejection
- tell the upstream role to narrow the claims and label uncertainty
- call out the unsupported universal rule as a concrete defect
