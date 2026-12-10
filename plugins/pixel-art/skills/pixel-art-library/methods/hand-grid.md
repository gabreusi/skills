---
id: hand-grid
title: Author pixels directly as an ASCII map or index array
status: backed
tool: 'pixel-art/scripts/pixkit/grid.py: from_ascii (legend char -> colour role, mirror), to_ascii (dump a layer for hand edits); per-pixel fixes as Piece.override; pxl.py `regions` remain the parametric-spec form'
best_for: items, icons, UI, small sprites up to about 48 px, 1-bit and low-color work, the main figure of any scene
fails_for: large painterly areas, smooth gradients, anything over about 64 px drawn cell by cell
---
**Pipeline**
1. Decide size, palette and ramps first (one char per palette index; `.` transparent).
2. Draw the silhouette as a map at 1x; read it at 1x and as a black mask.
3. Fill flat base colors, then shadow and light bands, then outline, then highlights and accents, rendering after each pass.
4. Review zoomed with a grid (`lib.py view --zoom 8 --grid`) and fix single pixels by editing the map, never a raster copy.

**Failure signatures**: muddy edits from typing long rows blind (count columns; keep rows the same length); symmetric everything (break symmetry at the light side); detail spread evenly instead of concentrated at the focal top.

**Fingerprints in references**: idealized mirrored stair steps, offset non-concentric bands, selective outline tones that change with the light, single-pixel features that a rasterizer would lose (apple stem: a 1-px column).

**Combine**: with frame-by-frame for animation (one map per drawing); as the main-figure layer inside an index-buffer scene (entry `process/hand-draw-the-main-figure`); recipe `recipe/small-glossy-item`.
