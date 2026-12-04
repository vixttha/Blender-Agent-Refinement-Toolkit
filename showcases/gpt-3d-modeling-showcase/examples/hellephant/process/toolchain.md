# Hellephant — direct Blender authoring

Owner direction: use Blender directly, not image-to-3D generation. DEC-003 supersedes DEC-002. Preserve the original five PNGs as reference data; do not download or invoke TripoSR, TRELLIS, Hunyuan3D or any other reconstruction generator.

## Execution
Use standard free public GitHub-hosted ubuntu-24.04 runners. Reuse the existing verified showcase Blender 4.5.17 archive pin and BART fixed inspection/conversion interfaces where applicable. Review asset-specific Blender Python before invoking headless Blender; never execute embedded or unreviewed imported scripts. No paid services, GPU runners or BART core changes.

## Work sequence
1. Commit the five unchanged PNGs and validate their hashes.
2. Set up reference-aligned orthographic cameras and consistent axes/scale. Master controls visual identity; front, left, rear and right guide silhouette, proportions and anatomy. Record discrepancies rather than treating generated references as calibrated scans.
3. Build primary continuous torso, shoulders, hips, four legs, head and trunk using native mesh construction, sculpting/remesh and smoothing as appropriate. Maintain organic anatomical transitions; no visible spherical assemblies.
4. Refine ears, tail, tusks, eyes, feet and wrinkle detail. Inspect clay renders before applying materials.
5. Author integrated basalt relief, rock plates, wrinkles, emissive lava fissures, molten tusk tips and subtle eyes; bake portable maps as needed for GLB.
6. Save editable BLEND, export static GLB, generate five reference-aligned views plus clay, wireframe and detail renders, and build an offline HTML viewer.
7. Reopen native project; verify topology, finite geometry, material/export fidelity and static-only scope on real Blender. Independently inspect GLB and review visuals against all five images.
8. Solo Internal Auditor review and owner candidate acceptance. No merge or release without separate authorization.

Historical feasibility research is retained in process/research/image-to-3d-feasibility-historical.md but is not a development gate.
