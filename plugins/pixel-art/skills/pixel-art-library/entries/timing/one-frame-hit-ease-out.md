---
id: timing/one-frame-hit-ease-out
type: rule
title: Snap the struck part to its extreme in one frame, then ease back with halving steps
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [hit]
  colors: [8, 16]
  size: [24, 52]
  not_for:
    - "the attacker's own strike: timing/attack-anticipate-strike-recover"
topic: [timing, spacing]
method: [frame-by-frame]
numbers:
  - v: "impact 4.3 px on a 28 px bust in one 100 ms frame (10-15% of width)"
    basis: measured
  - v: "recovery 2.3, 0.6, 0.2 px; then a 300-500 ms hold"
    basis: measured
evidence:
  - look: "glove already in contact, head shifted left, eyes shut, fleck at the mouth"
sources: [ref-096]
failure_modes:
  - "Any frame between idle and impact makes the blow soft."
---
Jump straight from idle to the hit pose with a new expression; return over 3-5 frames, each step about half the last, then hold.
