# Design decisions

- Static prop, 0.975 m tall in source coordinates (rescale for game use).
- Four closed lathed component meshes; intentional assembly overlaps, not a boolean-unioned print-ready solid.
- Three opaque material assignments, faceted 24-sided silhouette, no UV textures or animation.
- Source OBJ/MTL is data, converted through fixed BART operations; no generated Blender scripts.
