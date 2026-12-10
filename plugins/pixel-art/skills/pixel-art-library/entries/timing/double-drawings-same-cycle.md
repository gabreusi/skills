---
id: timing/double-drawings-same-cycle
type: rule
title: Add inbetweens by doubling drawings at the same cycle length, keys unchanged
scope:
  kind: [character]
  view: any
  material: any
  motion: [run, walk]
  colors: [4, 22]
  size: [17, 64]
  not_for:
    - pixel-averaged inbetweens (pose them instead)
topic: [timing, cycle]
method: [frame-by-frame]
numbers:
  - v: "8 x 160 ms or 16 x 80 ms, both 1280 ms; 640 ms per step"
    basis: measured
  - v: "walk: 6 x 200 ms or 12 x 100 ms, both 1200 ms"
    basis: measured
evidence:
  - look: "8-frame runner's key, identical to frame 0 of the 16"
sources: [ref-121, ref-138]
failure_modes:
  - "Blended inbetweens create mixed colors."
---
Draw the keys at 160 ms, then pose one inbetween from halfway joint angles between each pair and halve every hold, so cycle length and keys stay the same.
