---
id: cycle/quadruped-offset-bipeds
type: rule
title: Walk a quadruped as two bipeds, the front pair a quarter cycle behind
scope:
  kind: [creature]
  view: [side]
  material: any
  motion: [walk]
  colors: [7, 15]
  size: [21, 46]
  not_for:
    - "insects, spiders; trots (half-cycle offset)"
topic: [cycle, timing]
method: [frame-by-frame]
numbers:
  - v: "8 x 100 ms; footfalls on frames 0, 2, 4, 6"
    basis: measured
  - v: "fore legs = hind cycle shifted 2 of 8 frames"
    basis: measured
  - v: "top bob 2 px, centroid 0.7, paws 0"
    basis: measured
evidence:
  - look: "two stick bipeds joined by one body; near legs yellow, far red"
sources: [ref-117]
failure_modes:
  - "Both legs of one side lifting together reads as a pace."
---
Animate one biped leg cycle on the hind legs and repeat it on the fore legs N/4 frames later; footfalls go hind, fore, then the other side.
