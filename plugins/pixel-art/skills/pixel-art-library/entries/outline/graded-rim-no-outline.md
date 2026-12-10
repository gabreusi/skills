---
id: outline/graded-rim-no-outline
type: rule
title: Drop the outline on a large subject and run a 1-px rim graded by how the edge faces the light
scope:
  kind: any
  view: any
  material: any
  colors: [11, 39]
  size: [30, 175]
  not_for:
    - "under 60 px on mid or light grounds"
topic: [outline, light]
light: [key-top, key-top-left, key-top-right]
method: [vector-raster, parametric-spec]
numbers:
  - v: "rim white, #c7d8eb, #9591c7 as the edge turns from up to side"
    basis: measured
  - v: "lit edge 2 px of L .78 over a flat L .21 backing (kelp)"
    basis: measured
evidence:
  - look: "white fin edge fading to lavender, no dark line"
  - look: "canopy ringed pale yellow left, orange right, red at the base"
sources: [ref-018, ref-031, ref-062]
failure_modes:
  - "An even rim on every edge reads as pillowing."
---
Skip the dark contour; run a 1-px rim at or just inside the edge, brightest where it faces the light, a step darker as it turns away.
