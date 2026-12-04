# Hellephant toolchain and feasibility plan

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

Official repository: https://github.com/VAST-AI-Research/TripoSR

The official README describes TripoSR as reconstruction from a single image. Its command accepts one or more image paths, but the inspected `run.py` loops over those images and invokes the model separately for each image; it does not fuse the images into one multi-view reconstruction. The inspected code also selects CPU when CUDA is unavailable. CPU runtime, peak memory and output quality on a standard GitHub runner have not been measured.

**Proposed test:** run a bounded CPU feasibility benchmark on a standard public `ubuntu-24.04` runner. If it completes within an agreed timeout and memory envelope, process the five images independently for comparison, not as a single multi-view input. Use the master reconstruction as a possible base and the other four outputs as diagnostic references. This is an experiment, not a selected production pipeline.

### Microsoft TRELLIS — true multi-image conditioning, GPU blocked

Official repository: https://github.com/microsoft/TRELLIS

The official README documents multi-image conditioning, but labels it experimental and warns that inconsistent views may reduce quality. It also requires an NVIDIA GPU with at least 16 GB of GPU memory. Standard public GitHub-hosted runners provide CPU/RAM/SSD specifications and do not list an NVIDIA GPU. Therefore TRELLIS is not currently a runnable $0 standard-runner option for this project.

### Tencent Hunyuan3D — multi-view model family, GPU blocked

Official repository: https://github.com/Tencent-Hunyuan/Hunyuan3D-2

The repository lists Hunyuan3D-2mv as a multi-view image-to-shape model. The repository's model guidance reports 6 GB VRAM for shape generation and 16 GB for shape plus texture for the Hunyuan3D-2 family. The separate Hunyuan3D-2.1 repository reports 10 GB VRAM for shape generation, 21 GB for texture generation and 29 GB combined. These are GPU requirements; standard public GitHub runners do not provide the required GPU.

Hunyuan3D-2.1 source: https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1

### Standard public runner capacity

GitHub's current runner documentation lists standard public Linux runners such as `ubuntu-24.04` and `ubuntu-latest` with 4 CPU cores, 16 GB RAM and 14 GB SSD. These public-repository standard runners are free, but the published standard runner table does not provide an NVIDIA GPU.

Source: https://docs.github.com/en/actions/reference/runners/github-hosted-runners

## Decision status

No image-to-3D generator is selected yet. First test TripoSR's documented CPU fallback on a standard public runner and record actual runtime, peak memory, output validity and visual quality. Do not mislabel five independent TripoSR runs as multi-view reconstruction.

If CPU inference is impractical or produces insufficient geometry, stop and return the evidence before choosing a different route. A manual Blender authoring path can be evaluated, but it must meet the continuous-organic-anatomy requirement and must not fall back to visible primitive-sphere assembly.

## Proposed production flow after feasibility

1. Verify and commit the exact five reference image binaries.
2. Benchmark the selected image-to-3D route without paid services.
3. Generate a rough static base mesh, preserving the original input and model output.
4. Refine the anatomy and surface in reviewed Blender authoring code; preserve continuous torso/limb/trunk transitions.
5. Build basalt, wrinkle, rock-plate and emissive fissure materials.
6. Save editable `.blend`, export static `.glb`, and create a standalone viewer.
7. Run geometry, material, export, resource and visual checks on exact public-runner SHAs.
8. Conduct a solo Internal Auditor pass and return the exact candidate for owner acceptance.

Rigging, skinning, animation and dynamic elemental behavior are outside v0.0.1.
