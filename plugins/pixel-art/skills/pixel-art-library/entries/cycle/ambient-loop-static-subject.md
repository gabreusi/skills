---
id: cycle/ambient-loop-static-subject
type: rule
title: Loop a still scene by deforming foliage 1-2 px and flickering lights; keep the subject frozen
scope:
  kind: [scene]
  view: any
  material: [foliage, water, emissive, smoke, cloud, liquid]
  motion: [loop, secondary]
  colors: [12, 39]
  size: [67, 720]
  not_for:
    - subjects that act
topic: [cycle, timing]
method: [frame-by-frame, palette-animation, procedural]
numbers:
  - v: "<= 2.5% px change per frame; .4-.9% in small scenes"
    basis: measured
  - v: "2.8 s loop, 70 ms frames, 140 ms peak holds"
    basis: measured
evidence:
  - look: "vs f0: clover 1 px left, edges redrawn"
  - look: "vs f0: clouds reshaped, not shifted"
sources: [ref-053, ref-013, ref-015, ref-062]
failure_modes:
  - "Rigid shifts read as sliding."
---
Freeze the subject; nudge leaf, cloud or steam edges 1-2 px, pulse 2-3 lights twice a loop, hold peaks double.
