# Voltjaw source and artifact import

**Status:** re-import requested. The first import verified the source and archive but the repository-wide ignore rule excluded binary deliverables; this retry explicitly preserves them.

The next update to this file triggers `.github/workflows/showcase-import-voltjaw-v0.0.5.yml` on this branch. It will:
- Fetch exact v0.0.1–v0.0.5 branch heads and reject drift.
- Archive relevant Voltjaw source paths from those exact commits.
- Download the v0.0.5 Actions artifact from run 47038503161 / artifact 15686584844.
- Verify the outer ZIP digest and the 347-file internal SHA-256 manifest.
- Preserve the complete ZIP, extract the viewer, GLB, selected views and reports.
- Commit the durable archive to this branch using a standard public GitHub runner.

Expected ZIP SHA-256: `12a6a2b4d7b3610a539829f2612e4ba0f46ea5b971d13b8f02b0c0cad273b1b3`.

The original concept image bytes are not included because they were not retrieved from the source archive and public redistribution is not cleared. Both recorded fingerprints are preserved in the reference manifest.
