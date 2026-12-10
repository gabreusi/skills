---
id: depth/motif-shrinks-with-height
type: rule
title: Shrink one repeated ground motif linearly from the bottom edge to the horizon
scope:
  kind: [scene]
  view: [perspective]
  material: any
  colors: [16, 36]
  size: [86, 682]
  not_for:
    - side-view parallax planes
    - top-down maps
topic: [depth, texture]
method: [procedural, stamp-cluster]
numbers:
  - v: "4-5 px in the bottom 20% of the canvas, 2 px mid, 1 px at the horizon, linear with y"
    basis: measured
  - v: "flowers 3-6 px with a 1-px center near, 2x2 mid, 1x1 far"
    basis: measured
evidence:
  - look: "2-px florets mid-slope, 1-px dots near the ridge"
  - look: "4-6 px flowers low, 2-3 px higher"
sources: [ref-033, ref-064]
failure_modes:
  - "Even scatter at one size flattens the ground."
---
Repeat one motif (flower, crest, stone) over the ground and size it by its height on the canvas; place it in clumps, not an even scatter.
