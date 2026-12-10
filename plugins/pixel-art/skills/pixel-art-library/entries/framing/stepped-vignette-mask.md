---
id: framing/stepped-vignette-mask
type: rule
title: Enclose a scene with a vignette of one flat near-black and a stepped edge, cutting objects
scope:
  kind: [scene]
  view: any
  material: any
  colors: [40, 88]
  size: [169, 379]
  not_for:
    - "sprites of 32-64 px"
topic: [framing, composition]
light: [low-light]
method: [parametric-spec, vector-raster]
numbers:
  - v: "near-black on about 20-23% of the canvas"
    basis: measured
evidence:
  - look: "lower left: shaded steps end in flat #0d0d0d at a stepped border"
sources: [ref-003]
failure_modes:
  - "A smooth radial gradient adds colors and blur."
---
Lay the vignette last as one near-black color with a hard stair-stepped edge that cuts through steps and walls; never grade it.
