---
id: fx/exhaust-flash-first-decay
type: rule
title: "Loop an engine flame as a white flash frame, then smaller, darker frames"
scope:
  kind: [effect, vehicle]
  view: any
  material: [emissive, fire]
  motion: [loop]
  colors: [8, 18]
  size: [16, 128]
  not_for:
    - "steady thrust: a 2-4 frame flicker"
topic: [fx, timing]
light: [emissive]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "5 x 60 ms; area 186, 144, 115, 96, 52 px"
    basis: measured
  - v: "dominant ramp step 5, 3, 3, 1, 1; F0 white, 1-px rim one step down"
    basis: measured
evidence:
  - look: "5 panels: white disc, 32x8 spindle, bulb plus bit, 11x12 half-disc, small crescent"
sources: [ref-116]
failure_modes:
  - "A sine pulse (grow, shrink) reads as breathing."
---
Make frame 0 the largest and white, then shrink each frame by 20-45% and step the main color down the ramp in plateaus; cut back to the flash.
