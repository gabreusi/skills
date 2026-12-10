---
id: vector-raster
title: Draw layered vector shapes at high resolution and rasterize them to the grid by coverage vote (pxr.py)
status: backed
tool: 'pixel-art/scripts/pixkit/adapters.py from_svg (one <g id> per layer, fills named by role, crispEdges) + pixkit/raster.py, the role-buffer port of the earlier redo pxr.py: per-cell vote weighted by layer priority, mandatory layers, sub-pixel offset search (fixed across frames), temporal stability; accents and dither measured without gain'
best_for: characters and props of 32-128 px with clean graphic shapes, lo-fi illustration, flat or cel shading
fails_for: items under about 24 px where every pixel is a decision; glossy round forms (pillow shading, AA halos, off-grid highlights)
---
**Pipeline (pxr.py)**: one `<g id>` per semantic layer, back to front, with `data-priority` and `data-mandatory` on the parts that must survive (eyes, hands); render at k times the target; vote per cell; search the sub-pixel offset (fixed across animation frames); snap to the palette by color role, not by nearest color; hand-clean the result (`--edits`).

**Failure signatures**: concentric pillow shading, anti-aliasing halos toward the background, one outline color all round, highlights off the grid. Redo tests: nearest-color snapping changed a slime's hue and merged a key into the body; fine features under the cell size vanish unless mandatory.

**Fingerprints**: smooth curves with uneven stair steps, 2-px features where a hand artist would use 1, uniform outline.

**Combine**: hand-grid cleanup pass (cap about 5% of pixels); frame-by-frame by redrawing the vector per pose.
