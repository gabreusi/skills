---
id: cycle/boil-water-in-place
type: rule
title: Loop reflective water by re-breaking its dashes in place each frame, never translating them
scope:
  kind: [scene]
  view: any
  material: [water]
  motion: [loop]
  colors: [2, 3]
  size: [160, 320]
  not_for:
    - flowing water with a direction (scroll it)
topic: [cycle, texture]
light: [night]
method: [procedural, frame-by-frame]
numbers:
  - v: "20 frames x 60 ms; frame 20 equals frame 0"
    basis: measured
  - v: "2-4% of px change per frame; architecture 0%"
    basis: measured
  - v: "best shift between frames (0,0) with IoU 0.9+"
    basis: guard
evidence:
  - look: "lower row, frames 0, 5, 10, 15: white dashes on black lengthen, split and merge in place; the left light mass and posts stay fixed"
sources: [ref-001]
failure_modes:
  - "Shifting the ripples reads as a conveyor belt."
---
Freeze buildings and figures; each frame regenerate the dash breakup on the water so runs grow, split and merge without drifting.
