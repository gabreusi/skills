---
id: spacing/smear-stretch-then-catch-up
type: rule
title: Smear a thin part under 1 px a frame - stretch the front, then pull the back in
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle]
  colors: [15, 73]
  size: [22, 90]
  not_for:
    - "eyes, mouths, any exact-shape cluster"
topic: [spacing]
method: [frame-by-frame, subpixel-recolor]
numbers:
  - v: "dot: 3 px in 7 frames, widths 1,2,3,2,3,2,1"
    basis: measured
  - v: "hair tip 2 px tall on 1 frame of 12"
    basis: measured
  - v: "at most 2 px past rest, on at most 2 frames"
    basis: guard
evidence:
  - look: "hair tip col 9 spans rows 12-13; 1 px on f05 (row 12), f07 (row 13)"
sources: [ref-149]
failure_modes:
  - "Smeared eyes change the expression."
---
Push the front 1 px per frame, alternate back and front, then pull the back in; stretched pixels keep the part's colour.
