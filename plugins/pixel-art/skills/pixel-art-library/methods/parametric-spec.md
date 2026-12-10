---
id: parametric-spec
title: Regions plus material ramps plus one light model, rendered by script (pxl.py)
status: backed
tool: "pxl.py (plugins/pixel-art/skills/pixel-art/scripts/pxl.py): YAML spec with ASCII `regions`, material ramps with a volume per material (sphere, cylinder-x/y, box, flat, heightmap), one N·L light, global ordered dither, outline pass, overrides"
best_for: round or faceted props and items with one clear light (spheres, gems, potions, ingots), simple tiles, UI frames
fails_for: whole scenes with several light sources, organic forms, main figures, anything needing per-region dither choices
---
**Pipeline (pxl.py)**: write the spec (canvas, palette, view, light file, ASCII regions, legend, materials as dark-to-light ramps), `pxl.py render spec.yaml -o out/`, read ERROR/WARN, look at the preview and `-light.png`, fix in the spec, never the PNG.

**Where it fails**: the first generation test showed the spec could not express a scene: one N·L light, global dither and ASCII regions cannot hold several sources, form-following dither masks or hand-made organic contours (REDO-NOTES pipeline requirement 2). Concentric (pillow) bands appear when the normal field is a plain distance field; keep the light vector offset (entry `shading/offset-bands-not-concentric`).

**Fingerprints**: regular band spacing, the same light angle on every object, ordered dither anchored to the canvas.

**Combine**: hand-grid touch-up via `overrides` (highlights, cavities); tile-assembly through pxl.py `tiles`.
