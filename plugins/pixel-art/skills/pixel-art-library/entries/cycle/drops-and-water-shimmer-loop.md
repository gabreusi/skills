---
id: cycle/drops-and-water-shimmer-loop
type: rule
title: Animate a still scene with 2-px falling drops and a water shimmer
scope:
  kind: [scene]
  view: any
  material: [water, rain]
  motion: [loop, flicker]
  colors: [30, 66]
  size: [226, 507]
  not_for:
    - "foliage, steam or light flicker: cycle/ambient-loop-static-subject"
topic: [cycle, fx]
method: [procedural, frame-by-frame]
numbers:
  - v: "drops 2 px wide, 5-9 px long"
    basis: measured
  - v: "shimmer 4-6% of water px per frame; 12 x 180 ms"
    basis: measured
evidence:
  - look: "2x7 lilac-grey drop at x 83, y 185; absent in frame 0"
  - look: "lake rows 256-318: horizontal blue bands"
sources: [ref-023]
failure_modes:
  - "Shimmer outside the water boils the scene."
---
Keep the scene static; drop a few 2-px streaks and change a small share of water pixels per frame.
