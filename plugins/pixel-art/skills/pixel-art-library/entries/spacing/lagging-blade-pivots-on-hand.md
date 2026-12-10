---
id: spacing/lagging-blade-pivots-on-hand
type: rule
title: In an idle bob, let a held blade's tip lag the hand and pivot about the grip
scope:
  kind: [character]
  view: any
  material: any
  motion: [idle, sub-pixel, secondary]
  colors: [33, 73]
  size: [40, 90]
  not_for:
    - "parts not joined to a pivot (float freely)"
topic: [spacing]
method: [frame-by-frame]
numbers:
  - v: "tip lags 1 frame going down, 2 going up; pivot 3.8 degrees"
    basis: measured
  - v: "each link 0-2 frames after the one before; hood +2 to +3"
    basis: target
evidence:
  - look: "hand 1 row down, tip 1 row up (row 51); f07 tip at row 53"
sources: [ref-149]
failure_modes:
  - "Dropping the tip with the hand reads stiff."
---
Chain torso, hand, tip, cloth; a lagging tip rotates about the hand using its edge shades, no gap.
