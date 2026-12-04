# DEC-002 — Image-to-3D feasibility route

**Status:** superseded by DEC-003; no inference benchmark was performed  
**Applies to:** Hellephant v0.0.1

## Historical decision (inactive)

Test TripoSR's CPU path first on a standard public `ubuntu-24.04` runner. Do not assume that five image paths become one multi-view reconstruction.

## Verified pins

- TripoSR source: `VAST-AI-Research/TripoSR` at `107cefdc244c39106fa830359024f6a2f1c78871`.
- TripoSR model: `stabilityai/TripoSR` at `c1cf7716aed5aa6c1c5e174657791ef0e1327bde`.
- Checkpoint SHA-256: `429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee`.
- TripoSR source and model are published under MIT terms according to their official project/model records.
- `torchmcubes` CPU build candidate: `tatsy/torchmcubes` at `a9ac95aa329957ba646e7bb057f825f5dfa77f38`; the inspected README documents a CPU-only build without CUDA.

## Use of the five references

- The clean three-quarter master is the primary single-image candidate input.
- Front, left, rear and right views guide proportions, anatomy correction, surface placement and visual acceptance.
- TripoSR's inspected implementation processes each supplied image separately. If all five are processed, the result is five independent meshes, not one fused multi-view mesh.
- The generated images are not calibrated photogrammetry captures.

## Gate

Before authoring the Hellephant model, run a bounded CPU benchmark using the exact pinned source and model revision. Record elapsed time, peak memory, generated mesh counts, bounds, finite coordinates, connected components, output hash and failure details.

Proceed only if the run completes within the standard runner envelope and the geometry is useful as a base for Blender refinement. Otherwise stop and report the actual limitation. Do not switch to paid or GPU runners.

## Out of scope

This decision does not authorize a rig, animation, paid API, paid GPU runner, self-hosted machine, model-weight redistribution or a claim that TripoSR is a multi-view system.
