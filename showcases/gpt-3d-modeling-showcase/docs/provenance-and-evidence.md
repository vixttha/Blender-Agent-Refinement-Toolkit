# Provenance and evidence

## Minimum provenance

For every version, record:
- Example ID and version.
- Parent version and exact source commit SHA.
- Original input hashes.
- Authoring and validation source paths.
- Blender version/build and executable checksum where available.
- Python, Node and package versions.
- Runner OS/label, event, workflow and job URLs.
- Exact tested SHA and whether a PR run used a synthetic merge checkout.
- Transformation parameters and output SHA-256 values.
- Automated results, visual findings, failures and limitations.
- Owner acceptance as a separate explicit record.

## Receipts

Use `workflows/templates/run-record.json` as the starting contract. Keep one receipt per run. Never overwrite a failed receipt with a later passing run.

## Hashes

Use SHA-256 for source inputs, important outputs, archives and evidence packages. A checksum establishes byte identity, not correctness, authorship or permission.

## Artifact retention

GitHub Actions artifacts may expire. Important deliverables must be preserved in an authorized durable repository location or another explicitly approved free storage location. Record the original run and artifact ID even after copying. Verify the downloaded archive digest before extracting it.
