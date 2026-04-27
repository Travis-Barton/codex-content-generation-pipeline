# Coordinator Loop

Use this exact loop for each case in a suite manifest.

## Paths

Given:

- `results_dir`
- `case.name`

Use these default paths:

- generated artifact:
  `codex-control/test-artifacts/<case.name>.json`
- generator metadata:
  `<results_dir>/<case.name>.generator.json`
- worker raw response:
  `<results_dir>/<case.name>.worker-response.txt`
- worker review or output memo:
  `<results_dir>/<case.name>.review.md`
- judge result:
  `<results_dir>/<case.name>.judge.json`
- per-case machine summary:
  `<results_dir>/<case.name>.result.json`
- per-case human summary:
  `<results_dir>/<case.name>.summary.md`

## Per-Case Loop

1. Read the fixture prompt and expected JSON.
2. Spawn the generator subagent.
3. Have the generator write the synthetic artifact to the default artifact path.
4. Save the generator's compact metadata to `<case.name>.generator.json`.
5. Spawn the worker agent under test using the generated artifact path.
6. Have the worker write its human-readable memo to `<case.name>.review.md`.
7. Save the worker's raw final response to `<case.name>.worker-response.txt`.
8. Spawn the judge subagent with:
   - fixture prompt
   - expected JSON
   - generator metadata
   - worker raw response
   - worker memo contents
9. Save the judge result to `<case.name>.judge.json`.
10. Write a compact machine summary to `<case.name>.result.json`.
11. Write a short human summary to `<case.name>.summary.md`.
12. Continue to the next case.

## Failure Handling

- If the generator fails, mark the case failed and continue.
- If the worker fails, mark the case failed and continue.
- If the judge fails, mark the case failed and continue.
- Only stop the suite early if the coordinator itself cannot read the manifest or cannot write to the results directory.

## Important

- Keep stage artifacts on disk.
- Pass paths between stages.
- Do not inline large artifacts into the coordinator state unnecessarily.
