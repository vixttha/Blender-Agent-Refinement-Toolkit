# Voltjaw toolchain provenance

## v0.0.5 qualification
| Component | Recorded value |
|---|---|
| Runner | `ubuntu-24.04` |
| Python | 3.12 |
| Blender | 4.5.17, downloaded and checksum-verified |
| BART source | `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb` |
| Voltjaw source | `9b8d97496e4176c007d494fe808a8ebba6a13453` |
| Three.js | 0.180.0 |
| esbuild | 0.25.10 |
| Playwright | 1.55.0 |
| gltf-validator | 2.0.0-dev.3.10 |

The candidate pins direct npm dependency versions but has no `package-lock.json`; its original workflow used `npm install`. This historical reproducibility limitation is preserved, not silently repaired. Node itself was supplied by the runner and was not pinned in the original workflow.

The original workflow used a standard public Ubuntu runner, checksum-pinned Blender, the fixed BART CLI/worker, checked-in authoring and QA scripts, Playwright software rendering and Khronos glTF validation.
