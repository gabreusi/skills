---
id: form/cloth-tension-wedges-at-attachment
type: rule
title: Put parallel tapering fold wedges at a cloth's attachment; let slack folds converge
scope:
  kind: [prop, character]
  view: any
  material: [cloth]
  colors: [4, 7]
  size: [30, 200]
  not_for:
    - sprites near 16 px
topic: [form, shading]
method: [hand-grid, vector-raster]
numbers:
  - v: "wedges 1-3 px wide, 10-20 px long, 4-6 px apart near the rod"
    basis: measured
  - v: "pinch: 3-5 strokes fan from a point; 1 fold per 5-6 px of width"
    basis: guard
evidence:
  - look: "rows 6-28: dark wedges tapering down from the rod"
sources: [ref-084]
failure_modes:
  - "Too many folds read as noise."
---
Near pins and rods draw tension folds as parallel shadow wedges that taper away; lower down, run slack folds diagonally toward the lowest or pinched point.
