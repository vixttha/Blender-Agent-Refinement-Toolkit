# Pose-conditioned video lab

This isolated BART branch tests Blender motion driving AI video, **not** video-to-rig/mocap. Zero paid services; standard Ubuntu GitHub-hosted CPU runners only. No merge, production qualification, committed model weights, or second-duration experiment before verification.

## Evidence before this revision
- [First run](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50288701117): Blender failed before rendering due to missing EGL.
- [EGL retry](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50289020406): 17 frames and MP4 encoded; visual inspection found severe cropping and unusable motion framing. Disk check only; **inference did not run**.

## Current experiment
- 256 × 256, 17 frames, 8 FPS. A bone-parented mannequin raises, waves, and lowers one arm; the other stays still. The saved .blend is reopened and checked. Camera-projected BODY-18 joints produce color-skeleton conditioning frames directly, without extracting pose from RGB.
- Wan-AI/Wan2.1-VACE-1.3B-diffusers at `ec4d2cb062b548996b179d493fdd05340de702a1`. CPU wheels only; decode uses float32 VAE, text and video weights bfloat16. Prompt encoding and generation are separate processes so their weights are not resident together. Fixed seed 172; 12 steps. Checkpoints are downloaded at runtime, not redistributed.
- [Official model card and license](https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B-diffusers) (Apache 2.0) and [Diffusers Wan source](https://github.com/huggingface/diffusers/blob/v0.36.0/src/diffusers/pipelines/wan/pipeline_wan_vace.py). Upstream's demonstrated GPU paths do not establish CPU success. The approximation of pose colors and 256-pixel/12-step setup are experimental.
- The Actions run preserves the .blend, 17 PNGs, guides, pose frames, model-storage metadata, separate timing/memory data, inference logs and available MP4s. Review actual clips for framing, same anatomical arm and timing, full-body orientation, jacket consistency and severe artifacts. A green job is not proof of quality or motion adherence.

## Staged text compatibility
[Run 50290121706](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50290121706) verified the Blender guide, encoded the prompt on CPU (peak RSS 9,920,372 KiB) and loaded the video weights on CPU. Diffusers 0.35.2 rejected the embedding-only invocation before denoising. Diffusers 0.36.0 permits an omitted text prompt when embeddings are supplied. No AI video was produced in that run.

## First successful CPU inference, missing video export
[Run 50291174412](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50291174412) completed all 12 denoising steps and decoded 17 distinct frames. The inference process reported 553.396 seconds elapsed (including loading) and 12,572,144 KiB peak RSS. The separate inference runner lacked FFmpeg; the raw PNGs were not included in its artifacts, so the scene and motion could not be inspected. This revision installs and verifies FFmpeg on the inference runner before inference and uploads raw PNGs even if encoding fails. The five-second experiment remains gated on inspection of a real output.

## First verified CPU video: conditional pass
[Run 50293393091](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50293393091), exact source `a061520a44336c9106bb8a1c180faab209d287e4`: guide and inference jobs passed; [Wan evidence bundle](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50293393091/artifacts/17225247212) includes every frame and side-by-side video. ZIP digest verified; FFprobe verified 17 frames, 256×256, 8 fps, 2.125 seconds. Inference measured 9m06s wall clock including loading, peak RSS 12,516,544 KiB; text encoding separately took 60s. CPU-only torch 2.8.0 and standard public Ubuntu runner.

Visual review of all 17 frames: blue-jacket character, stable full-body framing, correct arm and broad raise/hold/lower timing. The mid-clip wrist motion is weaker than the input; on frames 15–17 the lowering hand blurs and leaves a distinct floating afterimage. Face and fingers are soft. This proves CPU video generation and coarse pose transfer, not exact pose or clean anatomy. No longer-duration trial yet.

Follow-up: raise denoising steps from 12 to 24; same size, frame count, seed, input pose and CPU constraints. Compare frames 15–17 before claiming improvement. This is one-variable quality adjustment, not a new architecture.

## Quality retry disposition: conditional feasibility; not production-ready
[Run 50295421310](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50295421310), source `031d33bd9a8a5c4e8e7fdb7f765e55731c421bbd`. [Artifact 17226192387](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit/actions/runs/50295421310/artifacts/17226192387) was checksum-verified, decoded and visually compared with the 12-step run. Both outputs are 17 frames, 256×256, 8 fps, 2.125 seconds. Video stage wall clock 6m53s on this runner, peak RSS 12,627,592 KiB. Do not compare speed across these two runners as a controlled benchmark.

The 24-step version improves the face and mostly suppresses the detached colored hand ghost, but the hand still disappears or smears on the downstroke (frames 15–17), with sleeve deformation on frames 4 and 15–16. Both wrist beats are still muted. The stable blue jacket, framing, and gross one-arm choreography show the rig conditioned genuine native video on the free CPU runner. Fine motion and anatomy do not meet the acceptance bar. The five-second experiment was not started. Keep these runs as a feasibility baseline; do not integrate into BART production. If revisited, prioritize a hand-aware pose guide or reference-conditioned approach rather than just raising the step count again.
