---
id: composition/one-object-one-side-of-boundary
type: rule
title: Keep an object that must read as one thing on one side of a hard value boundary
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 45]
  size: [107, 384]
  not_for:
  - thin forms (legs, ropes, roots) that cross on purpose
topic: [composition, readability]
method: [index-buffer]
numbers:
  - v: "failed test: a trap crossing the water line read as two separate things"
    basis: measured
evidence:
  - look: "trap split by the water line into two readable parts"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- A split view's hard line cuts one object into two shapes with different values.
---
Place each object that must read as a whole entirely above or below a hard value boundary (water line, horizon, shadow edge); only thin forms may cross it.
