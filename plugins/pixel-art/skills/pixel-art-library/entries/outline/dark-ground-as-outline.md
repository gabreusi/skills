---
id: outline/dark-ground-as-outline
type: rule
title: On a dark ground, skip the outline and let the ground draw the contour
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [4, 42]
  size: [10, 288]
  not_for:
    - mid or light grounds
topic: [outline, readability]
method: [hand-grid, paint-downscale]
numbers:
  - v: "edges 0.25+ L above a L 0.25 ground"
    basis: measured
  - v: "shadow edge black or step 1; lit edge step 3-4 of 5"
    basis: measured
  - v: "interior lines in the ground black, 1 px"
    basis: measured
evidence:
  - look: "bodies end on the dark ground"
  - look: "lit edges white, shadow edges into black"
sources: [ref-039, ref-047, ref-046]
failure_modes:
  - "An outline out of habit thickens 1-px features."
---
End each body on its own colors against the dark ground; let shadow-side edges merge into it and keep light-facing edges at the top steps.
