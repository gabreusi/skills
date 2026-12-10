---
id: cycle/soft-hood-bulge-travels-down
type: rule
title: Billow a soft hood after the key - a 1-px edge bulge runs down 2 rows a frame and shrinks
scope:
  kind: [character]
  view: any
  material: [cloth]
  motion: [idle, secondary, sub-pixel]
  colors: [33, 73]
  size: [40, 90]
  not_for:
    - "rigid head and shoulder masses"
topic: [cycle, spacing]
method: [frame-by-frame]
numbers:
  - v: "bulge rows 29-32, 31-34, 33-35 on frames 6-8"
    basis: measured
  - v: "top row 7, 4, 0 px; centroid overshoot 0.05-0.2 px"
    basis: measured
evidence:
  - look: "front edge col 58 filled rows 11-14; top row 1 empty"
sources: [ref-149]
failure_modes:
  - "A hood moving with the head reads as a helmet."
---
Outline-tween the hood top, smear its back point on the key, then run a bulge down the front edge.
