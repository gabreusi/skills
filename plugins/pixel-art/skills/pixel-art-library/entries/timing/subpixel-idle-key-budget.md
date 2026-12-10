---
id: timing/subpixel-idle-key-budget
type: rule
title: Key a 1-px idle bob on frames 1 and 6 of 10; next 2 frames for lagging parts, last 2 near-holds
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle, sub-pixel, loop]
  colors: [15, 73]
  size: [22, 90]
  not_for:
    - "walks, runs, attacks: key rough poses first"
topic: [timing, cycle]
method: [frame-by-frame, subpixel-recolor]
numbers:
  - v: "10 x 100 ms; px changed 348, 93, 69, 4, 4 | 380, 127, 28, 13, 3"
    basis: measured
  - v: "32x32: 12 frames, first 200 ms; body down on frames 5-7"
    basis: measured
evidence:
  - look: "key: body 1 row lower than f05, boots unmoved, blade tip still up"
sources: [ref-149]
failure_modes:
  - "Interpolating the body itself blurs the bob."
---
Shift the body a whole pixel only on the 2 keys; lagging parts land on the 2 frames after; before a key allow only a few anticipation pixels.
