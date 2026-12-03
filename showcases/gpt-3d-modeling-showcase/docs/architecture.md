# Showcase architecture

## Separation of concerns

Each example separates four concerns:

1. **Concept and process:** design brief, references, prompts, decisions, timeline and toolchain.
2. **Source:** Blender authoring/validation scripts, manifests and viewer source.
3. **Artifacts:** native projects, interchange exports, standalone viewers and rendered images.
4. **Evidence:** acceptance matrix, reports, workflow receipts, failures, visual audit, Internal Auditor review and checksums.

Do not confuse a script with its output, a generated artifact with its source, or an automated test with a visual judgment.

## Hierarchy

- Repository-root BART instructions and security rules govern the whole repository.
- Showcase-level instructions govern shared example conventions.
- Example-level records identify the individual asset and its rights.
- Version-level records identify an immutable source revision and its derived outputs.
- Evidence records are bound to exact SHAs and output digests.

## Versioning

A version is an immutable snapshot. Later versions add new directories; they do not rewrite earlier specifications, source snapshots, artifact hashes or failed evidence. `versions/index.json` records lineage and status.

## Engine and format neutrality

Use Blender native projects for editable source where available. Use glTF 2.0 / GLB for interoperable interchange when suitable. Engine-specific runtime behavior must be explicitly labeled and tested in the named engine. A browser reference viewer is not an engine adapter.

## Reproducibility

Pin tool versions and dependencies where practical. Preserve lockfiles when they are part of the original workflow. If an original workflow did not lock dependencies, record that limitation rather than retroactively claiming deterministic reproducibility.
