# Historical image-to-3D research — inactive

Superseded by DEC-003. Retained for decision lineage only. No benchmark was performed and no image-to-3D generator is authorized.

## Constraints

- Target: $0 incremental spend.
- Use standard public GitHub-hosted runners only for automated work.
- Do not assume a GPU is available on standard public runners.
- Keep image-generation and 3D-model weights pinned and provenance-recorded if used.
- Treat imported images, model files and model outputs as untrusted data.
- Use BART for supported inspection, conversion and repair operations; use reviewed Blender authoring code for detailed organic modeling.
- No paid inference API, paid GPU runner, self-hosted machine or mandatory external service.

## Verified candidate research

### TripoSR — CPU feasibility candidate, not a true multi-view reconstructor

Official code: https://github.com/VAST-AI-Research/TripoSR  
Pinned code revision inspected: `107cefdc244c39106fa830359024f6a2f1c78871`  
Code license: MIT  
Official model: https://huggingface.co/stabilityai/TripoSR  
Pinned model revision: `c1cf7716aed5aa6c1c5e174657791ef0e1327bde`  
Checkpoint: `model.ckpt`, 1,677,246,742 bytes  
Checkpoint SHA-256: `429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee`

The official README describes reconstruction from a single image. Its CLI accepts one or more image paths, but the inspected `run.py` loops over those paths and calls the model separately for each one. It does not fuse the five images into one multi-view reconstruction. The code selects CPU when CUDA is unavailable.

The upstream `run.py` also does not create the per-image output directory when `--no-remove-bg` is used, although it later writes the mesh inside that directory. A reviewed wrapper must pre-create the output directory before invoking it.

**Proposed test:** after the five reference binaries are committed, run a bounded CPU feasibility benchmark on a standard public `ubuntu-24.04` runner using the master reference. Record runtime, peak memory, output validity and exact hashes. If it completes, consider processing the four directional images independently for comparison. Independent single-view meshes are diagnostic references, not a fused multi-view result.

The master image is the primary candidate input. All four directional images remain required for anatomy review, proportion correction and final visual acceptance in Blender.

### CPU marching-cubes dependency

Official repository: https://github.com/tatsy/torchmcubes  
Pinned source revision inspected: `a9ac95aa329957ba646e7bb057f825f5dfa77f38`  
License: MPL-2.0

The inspected project README states that a CPU-only build is produced when no CUDA toolkit is present. It requires Python 3.9+, PyTorch, a C++20 compiler and CMake 3.24+. The standard Ubuntu 24.04 runner is a plausible build target, but the TripoSR/torchmcubes combination has not yet been tested there.

### Microsoft TRELLIS — true multi-image conditioning, GPU blocked

Official repository: https://github.com/microsoft/TRELLIS

The official README documents multi-image conditioning, but labels it experimental and warns that inconsistent views may reduce quality. It requires an NVIDIA GPU with at least 16 GB of GPU memory. Standard public GitHub-hosted runners do not list an NVIDIA GPU, so TRELLIS is not currently a runnable $0 standard-runner option for this project.

### Tencent Hunyuan3D — multi-view model family, GPU blocked

Official repository: https://github.com/Tencent-Hunyuan/Hunyuan3D-2

The repository lists Hunyuan3D-2mv as a multi-view image-to-shape model. Its model guidance reports GPU-memory requirements for shape and texture generation. The separate Hunyuan3D-2.1 repository reports 10 GB VRAM for shape generation, 21 GB for texture generation and 29 GB combined. Standard public GitHub runners do not provide the required GPU.

Hunyuan3D-2.1 source: https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1

### Standard public runner capacity

GitHub's runner documentation lists standard public Linux runners such as `ubuntu-24.04` and `ubuntu-latest` with 4 CPU cores, 16 GB RAM and 14 GB SSD. These public-repository standard runners are free, but the published standard runner table does not provide an NVIDIA GPU.

Source: https://docs.github.com/en/actions/reference/runners/github-hosted-runners

## Decision status

No image-to-3D generator is selected as the production route yet. TripoSR is the first CPU feasibility candidate because its official CLI has a CPU fallback and its marching-cubes dependency documents a CPU-only build. Its runtime and output quality on a standard runner remain unverified.

A genuine multi-view model cannot currently be assumed under the $0 standard-runner constraint. Do not mislabel five independent TripoSR runs as multi-view reconstruction. If the CPU benchmark is impractical or the geometry is too poor to refine into continuous elephant anatomy, stop and return the evidence before choosing another route.

## Proposed production flow after feasibility

1. Commit and verify the exact five reference image binaries.
2. Benchmark the pinned TripoSR CPU route on a standard public runner.
3. If feasible, use the master image for a base reconstruction and the four other images as separate comparisons and Blender modeling references.
4. Refine the anatomy and surface in reviewed Blender authoring code; preserve continuous torso/limb/trunk transitions.
5. Build basalt, wrinkle, rock-plate and emissive fissure materials.
6. Save editable `.blend`, export static `.glb`, and create a standalone viewer.
7. Run geometry, material, export, resource and visual checks on exact public-runner SHAs.
8. Conduct a solo Internal Auditor pass and return the exact candidate for owner acceptance.

Rigging, skinning, animation and dynamic elemental behavior are outside v0.0.1.
