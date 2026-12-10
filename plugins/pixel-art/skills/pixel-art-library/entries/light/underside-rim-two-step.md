---
id: light/underside-rim-two-step
type: rule
title: Backlight a rock's underside with a two-step saturated rim inside the outline
scope:
  kind: [prop]
  view: any
  material: [stone]
  colors: [5, 10]
  size: [40, 100]
  not_for:
    - sprites near 16 px; the rim must go
topic: [light, readability]
light: [backlight, rim]
method: [parametric-spec, hand-grid]
numbers:
  - v: "C about .18 then .12, L .68 then .88; 1-1.5% of the rock"
    basis: measured
  - v: "underside only, under 2%"
    basis: guard
evidence:
  - look: "rows 72-81: blue and cyan 1-2 px pixels inside the black bottom outline"
sources: [ref-119]
failure_modes:
  - "A rim all round flattens the rock."
---
Add the rim after highlights: a saturated blue run along the bottom edge inside the outline, with its lighter cyan step at the most backlit spots.
