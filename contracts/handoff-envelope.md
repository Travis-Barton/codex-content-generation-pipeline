# Handoff Envelope

Use this envelope whenever one agent hands work to another.
Write the substantive artifact to a file first, then return a compact envelope that points at that file.

## Required fields

```json
{
  "task_id": "string",
  "from_agent": "string",
  "to_agent": "string",
  "status": "ready | blocked | needs-human | done",
  "objective": "string",
  "deliverable": "short summary of the artifact",
  "artifact_path": "absolute or workspace-relative file path",
  "artifact_type": "research_packet | draft | edit_revision | decision_packet | other",
  "review_status": "not_reviewed | approved | revise | rejected",
  "next_agent": "string",
  "evidence": ["string"],
  "open_questions": ["string"],
  "recommended_next_step": "string",
  "memory_delta": {
    "file": "string",
    "proposed_changes": ["string"]
  }
}
```

## Rules

- Keep `objective` and `deliverable` explicit.
- Store the full artifact in a file and keep the envelope small enough that the orchestrator can route it without rereading the entire payload inline.
- Prefer writing worker artifacts under `codex-control/outbox/` so the next agent can read them directly in its own context window.
- Prefer Markdown for human-facing review memos and decision writeups when readability matters; use JSON when the artifact itself is structured data.
- `artifact_path` should point to the durable file the next agent is expected to read.
- Use `review_status` to communicate gate decisions that the orchestrator should trust rather than re-judge.
- Use `evidence` for facts, links, file paths, or quoted observations.
- Use `open_questions` only for unresolved items that materially affect the next step.
- Set `status` to `needs-human` only when a human decision is genuinely required.
- Propose memory changes in `memory_delta`; do not silently rewrite memory files.
