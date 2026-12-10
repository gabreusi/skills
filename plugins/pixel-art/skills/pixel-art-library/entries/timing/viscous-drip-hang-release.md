---
id: timing/viscous-drip-hang-release
type: rule
title: Time a thick drip as a long hang and bulge, then a 2-frame stretch and release
scope:
  kind: [effect, creature, prop]
  view: [side]
  material: [slime, liquid]
  motion: [loop]
  colors: [8, 16]
  size: [20, 90]
  not_for:
    - thin water, which needs a short hang and early particles
topic: [timing, silhouette]
method: [frame-by-frame, procedural]
numbers:
  - v: "hold 4; bulge 10 frames, +1 px per 2-3; stretch, detach in 2; 100 ms"
    basis: measured
  - v: "height 8, 11, 16, 22 px at constant width; neck 1 px, body 5 px+ wide"
    basis: measured
evidence:
  - look: "teardrop: 7-px body, 1-px outlined neck 20 rows long"
sources: [ref-086]
failure_modes:
  - "Even easing looks rigid; keep hang to release at 4:1 or more."
---
Let the source sag in uneven 1-px steps, thin the neck to 1 px while the body stays round, then stretch and drop it in 2 frames.
