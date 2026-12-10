---
id: process/reference-keep-values-reassign-hue
type: rule
title: Convert a photo reference by keeping its value plan and choosing new hues; never sample its colors
scope:
  kind: any
  view: any
  material: any
  colors: [35, 78]
  size: [96, 256]
  not_for:
    - sprites under 32 px
topic: [process, palette]
method: [hand-grid, paint-downscale]
numbers:
  - v: "52 colors drawn by eye from a photo of 83,443"
    basis: measured
  - v: "lights +30-70 deg to yellow; shadows -40-60 deg to magenta; neutrals < 2%"
    basis: measured
evidence:
  - look: "3 values: light island on the lit face, mid shadow, dark body"
sources: [ref-055]
failure_modes:
  - "Sampled colors give grey shadows and blended edges."
---
Posterize the reference to 2-3 values, keep that plan, then choose each tone's hue: lights toward yellow, shadows toward magenta; draw hard edges by eye.
