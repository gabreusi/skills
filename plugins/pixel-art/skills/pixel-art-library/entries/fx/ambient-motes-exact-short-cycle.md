---
id: fx/ambient-motes-exact-short-cycle
type: rule
title: Scatter 4-8 tiny sky-colored motes or butterflies on one exact 6-frame cycle
scope:
  kind: [scene, effect]
  view: any
  material: any
  motion: [loop, secondary]
  colors: [22, 48]
  size: [214, 480]
  not_for:
    - "action scenes; random re-seeded particles"
topic: [fx, cycle]
method: [frame-by-frame, stamp-cluster]
numbers:
  - v: "2-4 px sprites, 6 frames x 150 ms, repeated 10x in a 60-frame loop"
    basis: measured
evidence:
  - look: "frames 0-5: pale blue butterfly opens and closes, specks jitter 1-2 px"
sources: [ref-043]
failure_modes:
  - "A cycle that does not divide the loop leaves a seam."
---
Draw each mote as a 2-4 px sprite in a sky tint, flip wings or jitter it 1-2 px over 6 frames, and spread a few over the midground on the same exact cycle.
