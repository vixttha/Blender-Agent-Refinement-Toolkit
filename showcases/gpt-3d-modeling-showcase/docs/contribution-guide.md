# Contribution guide

## Adding an example

1. Create `examples/<example-id>/`.
2. Add `README.md`, `example.json`, concept brief, design decisions, process timeline and toolchain record.
3. Complete an asset-rights record before publishing source images or third-party files.
4. Add a version index and a version directory for every actual version.
5. Keep source, generated artifacts and qualification evidence separate.
6. Add a viewer only when it is a real, working deliverable; document local opening requirements.
7. Add exact runner receipts, hashes and limitations.
8. Run the shared validation workflow and the example's domain-specific checks.

## Naming

Use stable lowercase kebab-case example IDs and descriptive filenames. Preserve historical names in original source snapshots. Do not rename historical identifiers merely for cosmetic consistency.

## Review

Review changes for source preservation, rights, compatibility, reproducibility, security, visual fidelity, accessibility, documentation and evidence provenance. One contributor may perform all workflow passes; label a solo Internal Auditor review accurately.

## Binary assets

Prefer the smallest useful set of durable outputs. Record file sizes and SHA-256 digests. Do not add Git LFS as a mandatory dependency. Before committing large binaries, assess repository growth and whether a compact archive plus direct preview artifacts better serves users.
