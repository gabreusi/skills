---
id: cycle/shimmer-on-light-edges
type: rule
title: Loop a still scene by toggling about 1% of pixels, only on grass blades and light edges
scope:
  kind: [scene]
  view: any
  material: [grass, emissive]
  motion: [loop, sub-pixel, flicker]
  colors: [40, 124]
  size: [144, 379]
  not_for:
    - "flicker of whole areas"
topic: [cycle, light]
method: [frame-by-frame, subpixel-recolor]
check: "Changed px within 3 px of a light edge or on blades; under 1.5% per frame."
numbers:
  - v: "9 frames x 80 ms; 1.0-1.2% of px per frame; seam = a step"
    basis: measured
  - v: "grass flicker about 140 ms"
    basis: measured
evidence:
  - look: "vs grass-f0: pixel 193,111 and cluster near 157,106 changed"
  - look: "grass tips at the sign base flicker"
sources: [ref-003, ref-034]
failure_modes:
  - "Toggles on flat areas read as noise."
---
Freeze the masses; each frame recolor a few pixels or small clusters on blade tips and beam or water edges, never moving shapes.
