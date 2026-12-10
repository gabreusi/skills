---
id: fx/break-in-four-stages
type: rule
title: Hide a breaking prop behind a dark burst while it turns into pieces
scope:
  kind: [prop, item]
  view: any
  material: any
  motion: [impact]
  colors: [12, 25]
  size: [12, 60]
  not_for:
    - "crystals on dark grounds: use a pale cover"
topic: [fx, timing]
method: [frame-by-frame, procedural]
numbers:
  - v: "impact change under 25% of the burst peak; 2-4 cover frames; 6-30 settle"
    basis: measured
  - v: "holds: first pose 640-720 ms, last 900-1200 ms at 80 ms ticks"
    basis: measured
evidence:
  - look: "near-black blob 1.5x the vase with flat brown shards on its rim"
sources: [ref-070]
failure_modes:
  - "Drawing the fracture instead of the cover looks stiff."
---
Never draw the fracture itself: change little on the hit, then cover the prop for 2-4 frames with an outline-colored blob ringed by shards. Give the first and last poses the longest holds.
