---
id: outline/monotonic-slope-runs
type: rule
title: Keep stair runs monotonic along a curve; fix any run that breaks the sequence
scope:
  kind: any
  view: any
  material: any
  colors: [8, 61]
  size: [14, 175]
  not_for:
    - straight edges of a fixed projection (use its run, e.g. 2:1 iso)
topic: [line, outline]
method: [hand-grid, vector-raster]
numbers:
  - v: "corrected ridge runs 5,4,3,3,2,1,1"
    basis: measured
  - v: "one uneven rim run kinks near (12,95)"
    basis: measured
  - v: "hanging line runs 6,4,3,2,1,1 from the anchor"
    basis: measured
evidence:
  - look: "the corrected ridge: run lengths shrink steadily along the curve"
  - look: "contour runs grow 1, 2, 4 downward"
sources: [ref-110, ref-125, ref-018, ref-021]
failure_modes:
  - "2,1,2 jitter reads as jaggies."
---
Along each curve let run lengths only grow or only shrink, turning only at an inflection.
