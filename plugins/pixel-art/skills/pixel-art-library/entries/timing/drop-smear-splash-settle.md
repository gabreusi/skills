---
id: timing/drop-smear-splash-settle
type: rule
title: Drop a liquid as a 1-2 frame smear, one big splash frame, then a long settle hold
scope:
  kind: [effect]
  view: any
  material: [liquid, water]
  motion: [impact]
  colors: [2, 3]
  size: [22, 49]
  not_for:
    - tweened splashes
topic: [timing, fx]
method: [frame-by-frame]
numbers:
  - v: "fall: 1-px smear 23-33 px long, 2 frames"
    basis: measured
  - v: "splash 32x21 at frame 9; puddle held frames 33-47"
    basis: measured
evidence:
  - look: "full splash right after the f8 smear"
sources: [ref-065]
failure_modes:
  - "Even fall spacing makes the drop float."
---
Show the fall as a thin smear for 1-2 frames, hit with the largest splash shape at once, shrink it over about 10 frames, then hold the puddle long.
