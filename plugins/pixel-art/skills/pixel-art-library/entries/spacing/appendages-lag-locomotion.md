---
id: spacing/appendages-lag-locomotion
type: rule
title: In walk, run and flap loops, let hair, cape, tail, weapon and head trail one drawing
scope:
  kind: [character, creature]
  view: [side, front]
  material: any
  motion: [run, walk, secondary]
  colors: [7, 36]
  size: [17, 55]
  not_for:
    - "rigid armor plates"
topic: [spacing, cycle]
method: [frame-by-frame]
numbers:
  - v: "quadruped head: body bob 1 frame late, 2 px; 6 head drawings in 8"
    basis: measured
  - v: "flyer: eye moves 1 px more than body on fast frames, never 2"
    basis: guard
evidence:
  - look: "runner's blade trails low, then swings up a drawing after the arm"
sources: [ref-122, ref-117, ref-146]
failure_modes:
  - "Hair moving with the body reads stiff."
---
Give each loose part the body's offset from the previous drawing, swinging opposite to it.
