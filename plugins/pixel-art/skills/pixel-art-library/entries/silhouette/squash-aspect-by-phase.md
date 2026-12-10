---
id: silhouette/squash-aspect-by-phase
type: rule
title: Set each phase's box ratio - crouch wide, stretch along travel, brake flat
scope:
  kind: [character, creature]
  view: [side]
  material: any
  motion: [run, jump]
  colors: [5, 12]
  size: [16, 42]
  not_for:
    - "quadrupeds; trees (bend instead)"
topic: [silhouette, spacing]
method: [frame-by-frame]
numbers:
  - v: "rest 11x24 (1:2.2), squash 14x19, stretch 25x16 (1.6:1), brake 30x11 (2.7:1)"
    basis: measured
  - v: "fast ball stretched about 1.25:1 along its path"
    basis: measured
evidence:
  - look: "runner flat out, about 25x15, rust dust behind"
sources: [ref-132, ref-081]
failure_modes:
  - "One box shape for all phases reads as a slide."
---
Size each phase's box from a ratio table (crouch wider, stretch along travel, brake low and wide) and redraw the pose inside it.
