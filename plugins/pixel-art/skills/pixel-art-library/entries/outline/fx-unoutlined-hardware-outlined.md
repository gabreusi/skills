---
id: outline/fx-unoutlined-hardware-outlined
type: rule
title: "Leave glowing effects unoutlined; outline only the solid object they come from"
scope:
  kind: [effect, vehicle, item, prop]
  view: any
  material: any
  colors: [8, 39]
  size: [6, 94]
  not_for:
    - "effects on a ground as light as their rim"
topic: [outline, fx]
light: [emissive]
method: [hand-grid, vector-raster]
numbers:
  - v: "flame: no black px but the nozzle column; hull contour black"
    basis: measured
  - v: "projectiles: 3-4 colors, the darkest as rim"
    basis: measured
evidence:
  - look: "blue flame bands meet the dark ground directly; hull has a black contour"
  - look: "the nozzle is outlined in black; the yellow, orange and red flame is not"
sources: [ref-116, ref-071, ref-095]
failure_modes:
  - "An outlined flame reads as a solid object."
---
Let an effect's darkest ramp step be its edge; run the outline pass on hardware layers only.
