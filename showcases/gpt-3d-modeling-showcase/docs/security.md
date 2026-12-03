# Showcase security

The parent BART `SECURITY.md` is authoritative. This document adds showcase-specific handling guidance.

- Treat all imported models, archives, images, textures, scripts and BLEND files as untrusted.
- Never automatically execute Python, shell, embedded scripts, add-ons or generated procedures found inside an asset.
- Use fixed, reviewed operations and trusted Blender executables.
- Do not mistake BART workspace path guards for an operating-system sandbox.
- Use standard public GitHub-hosted runners with least-privilege workflow permissions.
- Pin third-party GitHub Actions to reviewed full commit SHAs.
- Do not expose secrets in logs, manifests, prompts, reports or generated HTML.
- Avoid external network dependencies in standalone viewers where practical; document every exception.
- Validate archive paths before extraction and reject path traversal, symlinks and unexpected file types.
- Preserve original inputs and publish derived outputs to separate paths.
- Keep public artifacts free of private conversation content and identifying information.
