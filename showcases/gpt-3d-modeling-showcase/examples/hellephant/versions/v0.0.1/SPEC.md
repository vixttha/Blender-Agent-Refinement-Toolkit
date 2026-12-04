# Hellephant v0.0.1 — Static Lava Elephant

**Status:** planned; implementation not started  
**Parent version:** none  
**Working branch:** `Hellephant`  
**Baseline:** `BART-GPT-3D-MODELING-SHOWCASE` at `8e9edb0695d9c7e6b069f3d283ef8a504ed9ab25`

## Outcome

Create one highly detailed static African elephant with integrated volcanic-rock skin and dominant glowing lava fissures. Deliver an editable Blender project and a static GLB, supported by repeatable renders, a standalone viewer and exact-SHA evidence.

## In scope

- Reference intake and direct Blender mesh authoring using all five reference views.
- Organic elephant anatomy and continuous transitions across torso, shoulders, hips, legs, head and trunk.
- Hybrid elephant wrinkles and medium volcanic-rock coverage.
- Charcoal/dark-gray basalt, orange-red fissures with hot cores, subtly glowing eyes and molten tusk tips.
- Static PBR/emissive materials and optional subtle heat shimmer in presentation renders.
- Native `.blend`, static `.glb`, portable texture resources, visual captures and viewer.
- Geometry, material, export, provenance and visual validation.

## Out of scope

- Image-to-3D generators, model-weight downloads and inference benchmarks.

- Armature, bones, skin weights, rigging and animation.
- Walking or other movement.
- Dynamic fire, flowing lava simulation, particle systems or moving rocks.
- Environment, terrain, city, buildings, props, clothing, equipment or additional creatures.
- Game-engine-specific gameplay integration.
- Paid APIs, paid GPU runners, self-hosted runners or billed services.
- Changes to BART core or Voltjaw.

## Acceptance criteria

| ID | Observable criterion |
|---|---|
| AC-01 | The five exact reference images are preserved with source hashes and provenance. |
| AC-02 | The scene contains one elephant creature only; no accessory or environment assets are included. |
| AC-03 | The silhouette reads clearly as an African elephant with four anatomically placed legs, head, ears, trunk and tusks. |
| AC-04 | The stance is calm and naturally weight-bearing; the trunk hangs with a slight curl. |
| AC-05 | Face and ears retain natural elephant anatomy; eyes remain natural with a subtle amber glow. |
| AC-06 | Tusks read as stone with subtly molten tips. |
| AC-07 | Natural elephant wrinkles remain visible beneath medium volcanic-rock coverage. |
| AC-08 | Charcoal/dark-gray basalt and orange-red/yellow fissures dominate the visual identity; fissures are concentrated at joints and also distributed across the body. |
| AC-09 | Torso-to-limb, shoulder, hip, trunk and head transitions read as continuous organic anatomy; no ball-joint or primitive-sphere construction is visible. |
| AC-10 | Geometry is finite and valid; normals, degenerates, connected components and intentional intersections are inspected and reported. |
| AC-11 | The asset remains static: no armature, skinning, actions, animation tracks or moving parts are authored. |
| AC-12 | Topology and object organization do not unnecessarily obstruct possible future rigging, without sacrificing static quality. |
| AC-13 | The editable native Blender project reopens successfully in the pinned Blender version. |
| AC-14 | The GLB passes independent structural inspection and preserves the intended materials and textures. |
| AC-15 | Hero, front, left, rear, right, clay and wireframe/detail views are captured under recorded camera and lighting settings. |
| AC-16 | A standalone viewer opens locally and presents the static GLB with usable camera controls and documented offline behavior. |
| AC-17 | All source, output, reference and evidence hashes are recorded; public-runner receipts identify exact tested SHA, workflow/job, event, runner and tool versions. |
| AC-18 | A solo Internal Auditor review records findings and limitations; owner acceptance remains a separate explicit decision. |

## Dependencies and gates

1. Complete binary reference intake and verify all five SHA-256 values.
2. Establish reference-aligned anatomy and camera framing in Blender using the master plus all four directional images.
3. Author the geometry directly in Blender using reviewed asset-specific scripts and native modeling operations, without any image-to-3D generator.
4. Implement the smallest coherent static model candidate.
5. Run real Blender reopen/export checks and independent GLB validation.
6. Complete visual review and solo Internal Auditor review.
7. Return the exact candidate SHA for owner acceptance. No merge or release without separate authorization.

## Evidence

No model or qualification evidence exists at planning time. Do not mark any criterion complete until its source, artifact or exact-run receipt exists.
