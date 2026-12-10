---
id: fx/dither-fade-three-states
type: rule
title: Fade a sprite in or out in three states - solid, 50% checker with the background, gone
scope:
  kind: [effect, prop, scene]
  view: any
  material: any
  motion: [loop]
  colors: [7, 15]
  size: [10, 21]
  not_for:
    - "palettes with a blend color"
topic: [fx, dither, timing]
method: [frame-by-frame, palette-animation]
numbers:
  - v: "holds 1560, 480, 360 ms; solid at least 3x the transition"
    basis: measured
evidence:
  - look: "solid orange sun about 11 px wide over pale haze"
  - look: "same shape as a 1-px orange and haze checker"
sources: [ref-051]
failure_modes:
  - "Absent to solid in one step pops at the seam."
---
Keep the shape; in the middle state swap every other pixel for the background; hold solid longest and return through the same checker.
