---
id: spacing/partial-step-widen
type: rule
title: Move a flat edge 1 px by raising a short run first and widening it over 2-4 frames
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle]
  colors: [6, 13]
  size: [16, 64]
  not_for:
    - "fast moves: just step"
topic: [spacing]
method: [frame-by-frame, procedural]
numbers:
  - v: "bump spreads over 4 frames (100, 100, 200, 200 ms), then 1100 ms hold"
    basis: measured
  - v: "at most 4 transition frames per px"
    basis: guard
evidence:
  - look: "top bar: middle third 1 px up; middle bar: right half up"
sources: [ref-134]
failure_modes:
  - "Too many sub-steps bend the shape."
---
Lift one contiguous run of the edge 1 px, then widen the lifted run each frame until the whole edge has moved.
