---
id: cycle/mirror-half-cycle-front-walk
type: rule
title: In front and back walks, flip one step to make the other
scope:
  kind: [character]
  view: [three-quarter, top-down]
  material: any
  motion: [walk]
  colors: [10, 22]
  size: [17, 37]
  not_for:
    - "side views; one-sided props or light"
topic: [cycle, process]
method: [frame-by-frame]
numbers:
  - v: "frames 6-11 = frames 0-5 flipped; per-color counts equal"
    basis: measured
evidence:
  - look: "right foot low (row 27), specular x 4"
  - look: "flipped: left foot low, specular x 22"
sources: [ref-138]
failure_modes:
  - "A flipped side light or prop jumps sides."
conflicts:
  - "side view: cycle/other-leg-by-recolor"
---
Draw one step of a near-symmetric front or back walker; flip its frames for the other step.
