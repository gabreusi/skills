---
id: silhouette/fluid-no-square-corners
type: anti-pattern
title: No convex right-angle corners on a fluid silhouette; cut each with 1:1 steps
scope:
  kind: [creature, prop, effect]
  view: any
  material: [slime, liquid]
  colors: [8, 16]
  size: [20, 90]
  not_for:
    - frozen or rigid shapes such as ice and crates
topic: [silhouette, outline]
method: [hand-grid, vector-raster]
check: "Corner detector on the alpha mask; flag convex 90-degree corners."
numbers:
  - v: "each corner cut by at least 2 px of 1:1 steps"
    basis: guard
evidence:
  - look: "left: square slime block; right: corner cut in 2-px 1:1 steps"
sources: [ref-086]
failure_modes:
  - "A square corner reads as a solid block, not a fluid."
---
Round every outer corner of a fluid mass with a diagonal of 1:1 steps; let the outline follow it.
