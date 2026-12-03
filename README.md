# Voltjaw — The Electrical Predator | v0.0.1 candidate

Isolated asset prototype for [Blender-Agent Refinement Toolkit](https://github.com/vixttha/Blender-Agent-Refinement-Toolkit), using BART main at e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb. Original concept: charcoal crocodilian, four eyes (two per side), gold veins and dorsal spikes, conductive teeth, forked tail.

## Scope
- Authored low-detail articulated glTF/GLB model; seven named node-transform animation clips. Not a skinned armature, high-resolution sculpt, realistic locomotion, texture-baked model or finished game asset.
- Source: assets/voltjaw.glb and reproducible generator.mjs. Generator is standalone data authoring, not executable input to BART.
- BART fixed worker imports the GLB and saves a Blender project; an additional GLB export is tested for animation presence. No arbitrary Python or shell is passed to BART.
- The supplied reference is used visually; it is not embedded in this public branch. No release or merge authorized.

## Acceptance
Source GLB has four named eyes, four articulated leg chains, hinged jaw, eight tail pivots, two fork tips, seven clips. Verify reproducibility and real Blender import/save/export on free public runner. Visual fidelity, foot sliding, mesh intersections, skeletal skinning, animation fidelity and engine compatibility remain unqualified.
