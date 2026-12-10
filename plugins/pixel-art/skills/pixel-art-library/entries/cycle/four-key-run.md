---
id: cycle/four-key-run
type: rule
title: Key a side-view run on four poses - jump, fall, contact, recover
scope:
  kind: [character]
  view: [side]
  material: any
  motion: [run]
  colors: [4, 9]
  size: [24, 64]
  not_for:
    - quadruped gallops
    - 16 px sprites (bob shrinks to 2-3 px)
topic: [cycle, silhouette]
method: [frame-by-frame]
numbers:
  - v: "head top y 24, 25, 29, 31 at jump, fall, contact, recover"
    basis: measured
  - v: "recover 26 px wide vs 47 at jump (55%)"
    basis: measured
evidence:
  - look: "keys at frames 0, 2, 4, 6; legs swap at 8"
sources: [ref-121]
failure_modes:
  - "Equal-width poses lose compression; check head order jump < fall < contact < recover."
---
Per step, key the airborne pose with the head highest, the fall with limbs spread, contact with the front leg straight, and recover lowest and narrowest; swing arms opposite legs.
