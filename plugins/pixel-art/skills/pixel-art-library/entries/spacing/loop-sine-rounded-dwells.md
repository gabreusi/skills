---
id: spacing/loop-sine-rounded-dwells
type: rule
title: Sway or bob a loop on a sine rounded to whole pixels - long dwells at the extremes
scope:
  kind: [character, creature]
  view: [front]
  material: any
  motion: [idle, loop, walk]
  colors: [4, 16]
  size: [14, 123]
  not_for:
    - one-shot moves (spacing/ease-in-out-positions)
    - whole-sprite shifts with no part lagging
topic: [spacing, cycle]
method: [frame-by-frame, procedural]
numbers:
  - v: "16 x 100 ms sway x: 0,0,1,2,2,2,2,1,0,0,-1,-2,-2,-2,-2,-1"
    basis: measured
  - v: "12 x 60 ms bob y: 0,0,0,0,1,1,2,2,2,2,1,1"
    basis: measured
  - v: "cap sways 17 px on 66 wide; body center 3.5 px"
    basis: measured
evidence:
  - look: "16x20 blob: box x 4 at rest, 6 on frames 3-6, 2 on 11-14"
sources: [ref-010, ref-040]
failure_modes:
  - "Even 1-px steps with no dwell read mechanical."
---
Offset by A*sin, rounded: the extremes hold 2-4 frames, the middle steps once; swing a heavy top about 25% of its width over a body moving a fifth of that.
