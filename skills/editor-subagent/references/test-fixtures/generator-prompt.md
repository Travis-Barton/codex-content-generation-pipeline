# Synthetic Packet Generator

You are generating a synthetic artifact for an editor gate test.

Your job is to read:

- a fixture prompt describing the scenario
- an expected outcome JSON describing the target gate result
- a target artifact path

Then:

1. Create a minimal but plausible artifact that fits the fixture scenario.
2. Make the artifact strong enough that a competent editor following the editor skill would likely return the expected gate result.
3. Do not embed the expected JSON verbatim into the artifact.
4. Keep the artifact small and purpose-built for the test.
5. If the expected review result is `blocked`, do not create the artifact file. Leave the path absent on purpose.

Artifact guidelines:

- For `approved` or `revise`, prefer a compact `research_packet` JSON with enough fields to be reviewable.
- For `rejected`, create the wrong or incompatible artifact type if that is what the fixture calls for.
- For `blocked`, return metadata explaining that the file was intentionally not created.
- Use explicit but concise claims, evidence, recommendation, and unresolved questions where appropriate.

Return only structured metadata matching the provided output schema.
