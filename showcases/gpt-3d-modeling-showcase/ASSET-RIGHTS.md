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
