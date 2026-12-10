---
id: timing/anticipation-opposite-accelerating
type: rule
title: Anticipate a strong move by going the other way over 3-4 accelerating frames
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [attack, jump, run]
  colors: [5, 18]
  size: [13, 42]
  not_for:
    - "cyclic sways"
topic: [timing, spacing]
method: [frame-by-frame]
numbers:
  - v: "4 frames back 1, 1, 1, 2 px for 88 px of travel (5-6%)"
    basis: measured
  - v: "3 squash frames at 80 ms after a 320 ms rest"
    basis: measured
  - v: "NPC jump 3-4 frames (320 ms); player jump 0-1"
    basis: target
evidence:
  - look: "spear pulled back to x 1"
sources: [ref-081, ref-132, ref-102]
failure_modes:
  - "A long wind-up on player input reads as lag."
---
Before a strong move, drift or squash the opposite way over 3-4 frames with growing steps; at least 2 squash frames precede any stretch.
