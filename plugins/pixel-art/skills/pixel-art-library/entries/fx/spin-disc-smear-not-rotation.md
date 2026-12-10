---
id: fx/spin-disc-smear-not-rotation
type: rule
title: Spin a toothed disc by swapping in two smeared circle frames, never by rotating it
scope:
  kind: [prop, item]
  view: any
  material: [metal]
  motion: [loop, spin]
  colors: [14, 30]
  size: [24, 60]
  not_for:
    - "a figure swinging a prop: fx/spin-smear-bands"
topic: [fx, timing]
method: [frame-by-frame]
numbers:
  - v: "2 smear drawings alternated; spin-up and spin-down 2 frames each"
    basis: measured
evidence:
  - look: "toothed saw about 36 px, hub and dark ring, wedge shading"
  - look: "smear: plain circle of the same radius, hub and ring kept, broad pale wedges"
sources: [ref-095]
failure_modes:
  - "Rotated sprites break their stair-steps."
---
Replace the teeth with a circle of the same radius, keep hub and ring, and alternate two frames of broad wedges in the top step plus a paler tone.
