---
id: fx/exhaust-stretch-shed-squash
type: rule
title: "Shape exhaust frames as stretch, a shed tail piece, then squash"
scope:
  kind: [effect, vehicle]
  view: any
  material: [emissive, fire]
  motion: [loop]
  colors: [8, 18]
  size: [20, 48]
  not_for:
    - "flames under about 20 px long"
topic: [fx, silhouette]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "F1 32x8 (4:1), F3 11x12 (1:1)"
    basis: measured
  - v: "piece 2-5 px, 1-2 px gap, one step darker; white nozzle on F4"
    basis: measured
evidence:
  - look: "bulb at the nozzle tapering left, a 5x2 darker bit cut off by a 2-px gap"
sources: [ref-116]
failure_modes:
  - "Same shape every frame reads as a color blink."
---
After the flash stretch the flame along the thrust axis, detach a darker tail bit next frame, then squash it short; whiten the nozzle on the last frame.
