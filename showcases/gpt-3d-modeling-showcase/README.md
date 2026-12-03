# GPT 3D Modeling & Animation Showcase

A reusable collection of documented examples demonstrating how GPT-assisted workflows, BART and Blender can create, rig, animate, inspect and package 3D assets.

**Template version:** 0.0.1  
**Status:** Blank reusable template. No example asset is included on this branch.

This showcase documents evidence, not marketing claims. For every example, distinguish what was proposed, what source code generated, what Blender actually executed, what automated checks verified, what was visually reviewed, and what the owner accepted.

## Repository layout

- `docs/` — architecture, lifecycle, contribution, provenance, security and visual review standards.
- `workflows/` — reusable production and qualification procedures.
- `schemas/` — machine-readable contracts for examples, versions and evidence.
- `examples/` — independent example projects. Each example owns its concept, process, immutable version archives, artifacts and evidence.

## Start a new example

1. Read [the contribution guide](docs/contribution-guide.md), [asset rights policy](ASSET-RIGHTS.md) and [security rules](docs/security.md).
2. Create an example directory and a valid `example.json`.
3. Record concept sources and rights before publishing source or generated assets.
4. Preserve source inputs; generate outputs into version-specific artifact folders.
5. Capture prompts and decisions in sanitized, attributable records.
6. Run the relevant Blender, format, viewer and visual checks.
7. Record exact commit SHAs, runner/job links, toolchain versions and artifact hashes.
8. Keep proposed, implemented, technically verified and owner-accepted states distinct.

## Governance

The parent repository's root `AGENTS.md` remains authoritative. This directory's `AGENTS.md` adds showcase-specific requirements and cannot weaken BART security or governance.

Use standard free public GitHub-hosted runners. Do not add paid services, self-hosted runners, mandatory paid accounts or billed APIs. Do not merge into BART main, publish releases or change repository visibility without separate owner approval.

## Claims and limitations

A rendered screenshot is not proof of a native Blender project. A successful export is not proof of deformation quality. A structurally valid GLB is not proof of engine integration. Browser playback is not proof of real-device GPU performance. State the exact evidence and limitations for each claim.
