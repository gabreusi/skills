---
id: cycle/recolor-part-by-pose-facing
type: rule
title: When a swaying part turns away from the light, swap it to the darkest step for those frames
scope:
  kind: [prop, scene]
  view: any
  material: [foliage]
  motion: [loop, secondary]
  colors: [18, 39]
  size: [59, 132]
  not_for:
    - "rigid props that only translate"
topic: [cycle, light]
method: [frame-by-frame]
numbers:
  - v: "curled tip in the darkest green on frames 0-3 of 17 only"
    basis: measured
  - v: "frond mean green 134.7 bent to 160.0 upright"
    basis: measured
evidence:
  - look: "tip bent over: top in the darkest green"
  - look: "upright: top back in mid and light greens"
sources: [ref-031]
failure_modes:
  - "Fixed shading on a bending blade reads as a flat cutout."
---
Each frame, recolor regions whose normal faces away from the light to the darkest step; restore the lit steps as they turn back.
