---
id: fx/bubbles-rise-wobble-shrink
type: rule
title: Rise bubbles at 10-14 px/s with random 1-2 px sideways jitter; fade by shrinking
scope:
  kind: [effect]
  view: [side]
  material: [water, liquid]
  motion: [loop]
  colors: [8, 16]
  size: [16, 64]
  not_for:
    - bubbles in lockstep
topic: [fx, timing]
method: [procedural, frame-by-frame]
numbers:
  - v: "rings 9.5 px/s, chunks 14.3 px/s; sway 1.4-1.8 px; 800 ms loop"
    basis: measured
evidence:
  - look: "rings zig-zag 1-2 px up the stack; chunks shrink 3 px to 1 px"
sources: [ref-067]
failure_modes:
  - "A shared phase makes the column look like a conveyor."
---
Move each bubble up at a steady speed with a random 1-2 px side step and its own phase; fade it by shrinking, not by recolor.
