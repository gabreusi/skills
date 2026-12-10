---
id: timing/idle-fixed-period-slow-fall
type: rule
title: Keep an idle's period fixed when adding drawings; spend the extra drawing on the fall
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle]
  colors: [11, 24]
  size: [21, 46]
  not_for:
    - "actions with travel (jumps, attacks)"
topic: [timing, cycle]
method: [frame-by-frame]
numbers:
  - v: "600 ms: 2 x 300, 3 x 200 or 6 x 100 ms"
    basis: measured
  - v: "3 drawings: rise in one step, fall via a middle drawing (298 then 131 px changed)"
    basis: measured
evidence:
  - look: "6 drawings at 100 ms: down, catch-up, up, catch-up, down, catch-up"
sources: [ref-074]
failure_modes:
  - "An in-between on the rise makes the breath sag upward."
---
Pick the loop period first and divide it among 2, 3 or 6 drawings; snap up in one step and ease down through the in-between.
