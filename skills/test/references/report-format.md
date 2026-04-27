# Report Format

## Per-Case Machine Summary

Write `<results_dir>/<case.name>.result.json` like this:

```json
{
  "case": "approve-clean-research-packet",
  "fixture_prompt_path": "skills/.../approve-clean-research-packet.prompt.md",
  "expected_path": "skills/.../approve-clean-research-packet.expected.json",
  "artifact_path": "codex-control/test-artifacts/approve-clean-research-packet.json",
  "generator_metadata_path": "codex-control/test-results/.../approve-clean-research-packet.generator.json",
  "worker_response_path": "codex-control/test-results/.../approve-clean-research-packet.worker-response.txt",
  "worker_memo_path": "codex-control/test-results/.../approve-clean-research-packet.review.md",
  "judge_result_path": "codex-control/test-results/.../approve-clean-research-packet.judge.json",
  "passed": true,
  "normalized_review_result": "approved",
  "normalized_status": "ready",
  "normalized_next_agent": "writer",
  "summary": "One-line summary"
}
```

## Per-Case Human Summary

Write `<results_dir>/<case.name>.summary.md` with:

- case name
- pass/fail
- normalized review result / status / next agent
- the main reason
- important mismatches, if any
- the key artifact paths

## Suite-Level Report

Write these:

- `<results_dir>/report.json`
- `<results_dir>/report.md`

`report.json` should include:

- suite name
- manifest path
- generated time
- total cases
- pass count
- fail count
- result file paths for each case

`report.md` should include:

- suite name
- short suite description
- pass/fail counts
- one bullet per case
- failure bullets with the first useful failure signal
