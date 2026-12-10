---
id: fx/burst-erodes-to-crescents
type: rule
title: "Fade a burst by eroding each lobe from inside, keeping its box"
scope:
  kind: [effect]
  view: any
  material: [fire, emissive]
  motion: [impact]
  colors: [6, 16]
  size: [22, 66]
  not_for:
    - "smoke puffs (fx/smoke-lobe-lifecycle)"
topic: [fx, timing]
light: [emissive]
method: [frame-by-frame, procedural]
numbers:
  - v: "fire px 297, 194, 108, 61, 32 (x0.65 per frame); smoke x0.8"
    basis: measured
  - v: "burst change 831 to 57 px over 9 drawings (x0.6-0.8)"
    basis: measured
evidence:
  - look: "three lobes thin to crescents, then 1-px arcs"
  - look: "ring split in two crescents, outer contour kept"
sources: [ref-083, ref-103]
failure_modes:
  - "Shrinking the ball reads as deflating."
---
Keep the peak's box; each frame erase lobe interiors and demote colors one ramp step (crescents, arcs, sparks); smoke fades slower.
