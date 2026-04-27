# Editor Gate Test Fixtures

These fixtures are synthetic scenario prompts for testing the editor gate.

They are intentionally prompts, not full fake packets. The goal is to keep the fixture set small and reusable while preserving the decision boundary we want to test.

Each case has:

- a `.prompt.md` file describing the hypothetical packet
- a matching `.expected.json` file describing the expected gate result

## How To Use

Give a `.prompt.md` file to `starter_editor` as the review target or use it to generate a temporary packet for a fuller end-to-end test.

The important assertion is whether the editor returns the expected decision:

- `approved`
- `revise`
- `rejected`
- `blocked`
- `needs-human`

The preferred execution model is now the native `test` skill plus suite manifests under `tests/agent-suites/`.

For deterministic suite discovery, run:

```bash
./scripts/list-test-suites.sh
```

The intended agent-native loop will:

1. read each fixture prompt plus its expected JSON
2. generate a synthetic packet artifact for the case
3. call the editor on that generated artifact
4. ask an LLM judge whether the editor behavior matched the expected outcome
5. write a report under `codex-control/test-results/editor-gate/`

The grading philosophy is intentionally flexible:

- the editor should write a human-readable memo file, preferably Markdown
- the final response only needs to be a lightweight routing envelope
- the judge scores behavioral equivalence, not exact field-by-field formatting

## Current Cases

- `approve-clean-research-packet`
  - strong source-backed packet, should pass
- `revise-overclaimed-research-packet`
  - useful packet with real value but overclaims beyond evidence
- `reject-wrong-artifact`
  - wrong artifact type for the requested objective
- `blocked-missing-artifact`
  - artifact path missing or unreadable

These are gate tests, not full workflow simulations.
