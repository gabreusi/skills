---
id: cycle/jump-phase-poses
type: rule
title: Key a side-view jump on six poses, crouch to contact squash
scope:
  kind: [character, creature]
  view: [side]
  material: any
  motion: [jump]
  colors: [8, 18]
  size: [13, 28]
  not_for:
    - "top-down jumps"
topic: [cycle, silhouette]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "rise +1 px h, -1..2 w; apex arms out, h -2..3; fall arms up"
    basis: measured
  - v: "contact 13x11 from 9x19 idle: h 0.55-0.6, w about 1.4x"
    basis: measured
evidence:
  - look: "apex pose: both arms straight out from a narrow body"
  - look: "contact pose: squashed to 12 rows high, arms and legs wide"
sources: [ref-102]
failure_modes:
  - "Skipping the contact squash makes landings weightless."
---
Key crouch, a stretched rise, arms-out apex, arms-up fall, a wide low contact squash, then 2 recovery frames.
