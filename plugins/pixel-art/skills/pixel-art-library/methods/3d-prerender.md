---
id: 3d-prerender
title: Render a 3D model at the native size with toon or palette shading
status: backed
tool: 'pixel-art/scripts/pixkit/sdf.py: numpy SDF raymarcher (sphere, ellipsoid, capsule, box, cylinder, ground), orthographic side/front/3-4/iso views, one key light with cast shadows, N.L -> ramp steps at k x, reduced by the raster core'
best_for: tumbling or rotating objects with many angles (a spinning prop, a vehicle turning)
fails_for: round items (toon bands come out concentric), characters with expressive poses
---
**Pipeline**: model, light with one key, render each frame at the native size without anti-aliasing, quantize to the palette, then hand-fix silhouettes and highlights per frame.

**Failure signatures**: concentric toon bands, jittering edge pixels between frames, inconsistent pixel density when the object scales.

**Evidence status**: one sheet only; treat as a niche method.
