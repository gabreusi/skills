---
id: process/downscale-nearest-then-repair
type: rule
title: Shrink a sprite by nearest-neighbour only, then close the outline and redraw inside
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 16]
  size: [30, 67]
  not_for:
    - "posing or squashing: process/redraw-deformed-poses"
topic: [process, readability]
method: [paint-downscale, hand-grid]
numbers:
  - v: "outline pass changes about 4% of subject px (41 of 1036)"
    basis: measured
evidence:
  - look: "rescaled: gaps in the black contour at tentacle tips"
  - look: "after repair the 1-px contour is closed around every tentacle"
sources: [ref-118]
failure_modes:
  - "Bilinear resize adds colors; reject a changed palette."
---
Resample with nearest-neighbour, close every contour gap, merge checker remnants into two-tone clusters, then redraw teeth and shading.
