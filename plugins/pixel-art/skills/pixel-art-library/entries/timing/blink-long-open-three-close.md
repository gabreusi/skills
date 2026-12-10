---
id: timing/blink-long-open-three-close
type: rule
title: Blink with a long open hold and three 100 ms closing frames, eyes and brows only
scope:
  kind: [character]
  view: any
  material: any
  motion: [idle]
  colors: [12, 25]
  size: [34, 75]
  not_for:
    - "sprites with 1-px eyes: swap the eye pixel"
topic: [timing, cycle]
method: [frame-by-frame]
numbers:
  - v: "open 800 ms, 3 x 100 ms closing, open 5300 ms"
    basis: measured
evidence:
  - look: "lids lowered 1-2 rows over pale sclera, brows following"
sources: [ref-113]
failure_modes:
  - "Recoloring instead of redrawing the lids loses the closing shape."
---
Hold the eyes open 0.8-5.3 s, then redraw only the eyes and brows for three 100 ms frames as the lids drop and return.
