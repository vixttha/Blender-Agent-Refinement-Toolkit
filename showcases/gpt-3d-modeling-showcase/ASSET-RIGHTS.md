# Asset rights and attribution register

This file is a policy and record template. It does not grant rights or establish ownership by itself.

## Required per-asset record

| Field | Required record |
|---|---|
| Asset identifier | Stable ID and filename |
| Asset type | Concept art, reference, mesh, texture, rig, animation, audio, script or viewer |
| Origin | User-supplied, generated, authored, third-party or derived |
| Source | Exact source location or documented conversation provenance |
| Creator / rights holder | Only when known and appropriate to publish |
| License / permission | Exact license or permission evidence; never infer |
| Attribution | Required credit text, if any |
| Modifications | Material changes and derivative relationship |
| Public-use status | Cleared, restricted, private, unknown or pending |
| Evidence | Source hash, license file, permission record or citation |

## Rules

1. Do not publish a user-supplied reference image merely because it appeared in a conversation. Record its provenance and hash; publish its bytes only when public redistribution is authorized.
2. Do not infer that generated artwork, model geometry, textures or prompts all have identical rights.
3. Preserve third-party notices and license files for bundled dependencies.
4. Keep the BART repository license distinct from the rights status of individual example assets.
5. If permission or provenance is unknown, mark it unknown and exclude the asset from public distribution until resolved.
6. Do not include private chat transcripts, private links, credentials or personal identifiers.

## Example asset register

Add one row per asset. Empty fields are unresolved, not implicitly cleared.

| Asset ID | Path | Origin | Rights / license | Public-use status | Evidence |
|---|---|---|---|---|---|
| `EXAMPLE-ASSET-001` | `<path>` | `<origin>` | `<license or unknown>` | pending | `<source/hash>` |

## Voltjaw asset register — BART showcase installation

| Asset group | Origin / source | License or permission record | Public status |
|---|---|---|---|
| Original concept-sheet PNG | User-supplied in the original conversation; SHA-256 `96e52abe17047ebb642df3b470802fedabbaa8f897e519dd701f8be5f5af386e` | Original bytes were not retrieved into this archive; no separate public redistribution license recorded | Hash/provenance only; binary excluded |
| Original user-supplied JPEG | User-supplied in the original conversation; SHA-256 `c5b16533a34bc140c8db3bed4d8290b9daa36e06b49c4c7e7c1f2ace924bfacf` | Original bytes were not retrieved into this archive; no separate public redistribution license recorded | Hash/provenance only; binary excluded |
| Voltjaw source scripts | Historical Voltjaw branch snapshots; exact commits in `examples/voltjaw/versions/index.json` | BART repository has a root MIT license; preserve its notice. No separate asset-specific license is asserted here | Source archived |
| Generated native Blender projects, GLB, viewer, textures and renders | Exact v0.0.5 public-runner artifact 15686584844; archive SHA-256 recorded in v0.0.5 evidence | Owner authorized creation of this public showcase copy. No separate third-party reuse license or asset-specific license was recorded in the historical source | Public archive copy; downstream reuse license not separately stated |

The root MIT license must not be interpreted as proof that the original user-supplied concept artwork is MIT-licensed or that every generated asset has identical rights. The reference binaries remain excluded. The exact source hashes are retained so the originals can be reintroduced if recovered and cleared.
