---
id: cycle/dotted-contour-resampled
type: rule
title: Draw a ghostly figure as contour dots re-sampled every frame
scope:
  kind: [character, effect]
  view: any
  material: any
  motion: [loop]
  style: [1-bit, low-color]
  colors: [2, 4]
  size: [64, 144]
  not_for:
    - solid subjects that must read in a still frame
topic: [cycle, outline, fx]
light: [night]
method: [procedural]
numbers:
  - v: "50-70 dots re-sampled per frame plus about 30 that persist"
    basis: measured
  - v: "dots 1-2 px, spaced 1-3 px along the path"
    basis: measured
evidence:
  - look: "head-and-shoulders arc of 1-px light dots on black, x 104-200, rows 44-106"
  - look: "top row: same arc, dots moved each frame"
sources: [ref-001]
failure_modes:
  - "All dots fixed reads as a broken line; all re-sampled loses the shape."
---
Sample dots along a fixed contour path each frame, keep a small persistent set, and let the eye close the shape through the boil.
