---
id: spacing/outline-tween-row-widths
type: rule
title: Move a round mass 1 px by shrinking the row it leaves and growing the row it enters, 2 px a frame
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle]
  colors: [15, 73]
  size: [8, 90]
  not_for:
    - "parts under about 6 px wide: value-tween"
topic: [spacing, outline]
method: [frame-by-frame, subpixel-recolor]
numbers:
  - v: "12 px disc, 1 px in 4 frames: top row 4,2,0,0, next 8,6,6,4; area 110-112 px"
    basis: measured
  - v: "32x32 crown row 6,4,0 going down, 0,3,5 coming up"
    basis: measured
evidence:
  - look: "disc top row 2 px, row below 6 px; bottom row still 6 px, nothing under it"
sources: [ref-149]
conflicts:
  - "flat edges: spacing/partial-step-widen"
failure_modes:
  - "Area swinging over 2% reads as breathing."
---
Over 3 steps change edge rows by 2 px, centred: empty leaving rows early, fill entering rows late.
