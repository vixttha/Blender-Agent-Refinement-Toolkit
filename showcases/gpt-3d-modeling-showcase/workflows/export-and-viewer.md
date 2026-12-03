# Export and viewer workflow

1. Preserve the native Blender project as the editable source.
2. Export GLB/glTF with explicit units, transforms, materials, skins and animations.
3. Validate the export independently with a format validator.
4. Build a standalone viewer with clear local-opening instructions and documented dependencies.
5. Test camera controls, animation playback, resize behavior, error states and reduced motion.
6. Report external network requests; avoid mandatory CDNs for offline examples.
7. Compare the exported viewer with the native Blender source.
