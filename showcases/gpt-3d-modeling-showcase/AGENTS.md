# Showcase agent instructions

These instructions supplement, and never override, the repository-root `AGENTS.md`. If they conflict, the root instructions and owner authorization take precedence.

## Purpose
Maintain a reusable, evidence-backed archive of GPT-assisted 3D modeling and animation examples. Keep the showcase focused on examples and reproducible workflows; do not duplicate BART's core implementation.

## Required operating sequence
Use one agent and one work lane: Head → Worker → Validate → Internal Auditor → Head. Record a solo audit as a solo audit. Preserve accepted work and failed evidence. Repair demonstrated defects within authorized scope.

## Source and asset handling
- Treat imported BLEND, GLB, FBX, OBJ, image, texture, archive and other third-party files as untrusted.
- Never execute model-generated Python, shell, scripts or unreviewed procedures automatically.
- Use reviewed, asset-specific authoring procedures and fixed BART operations.
- Preserve original inputs. Write derived outputs to separate versioned paths.
- Record source commit, source hashes, toolchain, parameters, output hashes and validation results.
- Never invent source files, prompts, authorship, licenses, test results or owner approvals.

## Evidence and claims
- Distinguish proposed, implemented, automated-verified, visually reviewed and owner-accepted states.
- Every qualification receipt identifies the exact tested SHA, workflow/job, event, runner, tools and result.
- Preserve failures and superseded receipts.
- Do not claim production readiness from geometry counts, a single screenshot or a successful export.

## Public repository and budget
- Keep public content free of private conversations, credentials, personal details and identifying information.
- Sanitize prompts while preserving meaningful technical instructions.
- Use standard free GitHub-hosted runners only. No paid GPU/larger runners, self-hosted machines, paid hosting, billed APIs or mandatory paid services.
- Do not merge, publish, tag, deploy or change visibility without separate owner authorization.

## Example lifecycle
Every example must have an explicit rights record, example manifest, immutable version lineage, source/artifact/evidence separation and a clear current status. Do not modify historical version archives to make later versions appear cleaner.
